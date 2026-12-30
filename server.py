"""CoderPad-style web UI for the practice problem sets.

    python3 server.py              # then open http://127.0.0.1:8000
    python3 server.py --port 9000

Locally it serves web/index.html, loads and saves sets/<set>/problems/NN-slug/solution.py,
and runs tests through run.py's run_tests(), so results always match the command line.

On Vercel this file is the entrypoint: Vercel loads the WSGI `app` below. Hosted mode
sends code with each run instead of saving it to disk, and runs it in a throwaway
Vercel Sandbox VM (sandbox_runner.py), never inside the function itself. If the
PRACTICE_PASSWORD env var is set, /api/run also requires it in an X-Practice-Password
header; unset means open. Hidden tests always return only name, status and runtime.
"""
import argparse
import hmac
import json
import os
import tempfile
from dataclasses import asdict
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from run import (
    DEFAULT_SET, SETS_DIR, STUB, TestCase, collect_tests, list_problems, list_sets, problems_dir,
    reference_output, reference_path, resolve_problem, resolve_set, run_tests,
)

WEB_DIR = Path(__file__).resolve().parent / "web"
STATIC_TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript"}
HOSTED_TIMEOUT_SECONDS = 6   # per test
HOSTED_BUDGET_SECONDS = 40   # per run; leaves room for VM boot under the function's maxDuration
MAX_BODY_BYTES = 1_300_000
MAX_CODE_BYTES = 200_000
MAX_CUSTOM_CASES = 10
MAX_CUSTOM_CHARS = 50_000  # per custom input or expected output
FAILED = ("FAIL", "CRASH", "TIMEOUT")


def first_heading(path, fallback):
    for line in path.read_text().splitlines():
        if line.startswith("#"):
            return line.lstrip("# ").strip()
    return fallback


def problem_title(set_name, name):
    return first_heading(problems_dir(set_name) / name / "README.md", name)


def set_title(set_name):
    spec = SETS_DIR / set_name / "SPEC.md"
    return first_heading(spec, set_name) if spec.exists() else set_name


def lookup(set_ident, problem_ident=None):
    """Resolve URL ids against the real directory lists (no path traversal)."""
    try:
        set_name = resolve_set(set_ident)
        return set_name, resolve_problem(set_name, problem_ident) if problem_ident else None
    except ValueError:
        return None, None


def parse_custom(raw):
    """Validate the request's custom cases: a list of {"input": str, "expected": str|None}."""
    if raw is None:
        return []
    if not isinstance(raw, list) or len(raw) > MAX_CUSTOM_CASES:
        raise ValueError(f"custom must be a list of at most {MAX_CUSTOM_CASES} cases")
    cases = []
    for case in raw:
        text = case.get("input") if isinstance(case, dict) else None
        expected = case.get("expected") or ""
        if not isinstance(text, str) or not isinstance(expected, str):
            raise ValueError("each custom case needs a string input")
        if len(text) > MAX_CUSTOM_CHARS or len(expected) > MAX_CUSTOM_CHARS:
            raise ValueError(f"custom inputs and outputs are limited to {MAX_CUSTOM_CHARS} characters")
        cases.append((text, expected))
    return cases


def json_response(status, obj):
    return status, "application/json", json.dumps(obj).encode()


class App:
    """Framework-free request logic shared by the local server and the Vercel WSGI app."""

    def __init__(self, hosted):
        self.hosted = hosted

    def handle(self, method, path, headers, body):
        """Return (status, content_type, body_bytes). headers is a dict with lowercase keys."""
        parsed = urlsplit(path)
        parts = [p for p in parsed.path.split("/") if p]
        query = {k: vals[0] for k, vals in parse_qs(parsed.query).items() if vals}
        if method == "GET":
            return self.get(parts, query)
        if method == "PUT":
            return self.put(parts, body)
        if method == "POST":
            return self.post(parts, headers, body)
        return json_response(405, {"error": "method not allowed"})

    def problem_payload(self, set_name, name):
        pdir = problems_dir(set_name) / name
        return {
            "set": set_name,
            "id": name,
            "title": problem_title(set_name, name),
            "readme": (pdir / "README.md").read_text(),
            "solution": (pdir / "solution.py").read_text(),
            "stub": STUB,
            "examples": [
                {"part": t.part, "input": t.in_path.read_text(),
                 "expected": "\n".join(t.expected_lines())}
                for t in collect_tests(set_name, name)
            ],
            # Blank expected outputs on custom cases get filled from the reference
            # solution, which only exists locally (it isn't committed or deployed).
            "referenceExpected": not self.hosted and reference_path(set_name, name) is not None,
        }

    def ordered_sets(self):
        names = list_sets()
        if DEFAULT_SET in names:
            names = [DEFAULT_SET] + [s for s in names if s != DEFAULT_SET]
        return [{"id": s, "title": set_title(s)} for s in names]

    def get(self, parts, query=None):
        query = query or {}
        if parts == ["api", "config"]:
            return json_response(200, {"hosted": self.hosted, "defaultSet": DEFAULT_SET})
        if parts == ["api", "sets"]:
            return json_response(200, self.ordered_sets())
        if parts == ["api", "bootstrap"]:
            sets = self.ordered_sets()
            if not sets:
                return json_response(200, {
                    "hosted": self.hosted,
                    "defaultSet": DEFAULT_SET,
                    "sets": [],
                    "set": None,
                    "problems": [],
                    "problem": None,
                })
            requested_set = query.get("set")
            set_name, _ = lookup(requested_set) if requested_set else (None, None)
            if not set_name:
                set_name = DEFAULT_SET if any(s["id"] == DEFAULT_SET for s in sets) else sets[0]["id"]
            problem_names = list_problems(set_name)
            problems = [{"id": n, "title": problem_title(set_name, n)} for n in problem_names]
            requested_prob = query.get("problem")
            _, active_prob = lookup(set_name, requested_prob) if requested_prob else (set_name, None)
            if not active_prob and problem_names:
                active_prob = problem_names[0]
            return json_response(200, {
                "hosted": self.hosted,
                "defaultSet": DEFAULT_SET,
                "sets": sets,
                "set": set_name,
                "problems": problems,
                "problem": self.problem_payload(set_name, active_prob) if active_prob else None,
            })
        if len(parts) == 4 and parts[:2] == ["api", "sets"] and parts[3] == "problems":
            set_name, _ = lookup(parts[2])
            if not set_name:
                return json_response(404, {"error": "unknown set"})
            return json_response(200, [
                {"id": n, "title": problem_title(set_name, n)} for n in list_problems(set_name)
            ])
        if len(parts) == 5 and parts[:2] == ["api", "sets"] and parts[3] == "problems":
            set_name, name = lookup(parts[2], parts[4])
            if not name:
                return json_response(404, {"error": "unknown problem"})
            return json_response(200, self.problem_payload(set_name, name))
        filename = "index.html" if not parts else "/".join(parts)
        target = (WEB_DIR / filename).resolve()
        if target.parent == WEB_DIR and target.is_file() and target.suffix in STATIC_TYPES:
            return 200, STATIC_TYPES[target.suffix], target.read_bytes()
        return json_response(404, {"error": "not found"})

    def put(self, parts, body):
        if not (len(parts) == 6 and parts[:2] == ["api", "sets"] and parts[3] == "problems"
                and parts[5] == "solution"):
            return json_response(404, {"error": "not found"})
        if self.hosted:
            return json_response(403, {"error": "saving to disk is local-only"})
        set_name, name = lookup(parts[2], parts[4])
        if not name:
            return json_response(404, {"error": "unknown problem"})
        (problems_dir(set_name) / name / "solution.py").write_bytes(body)
        return json_response(200, {"saved": True})

    def authorized(self, headers):
        expected = os.environ.get("PRACTICE_PASSWORD", "")
        if not self.hosted or not expected:
            return True
        given = headers.get("x-practice-password", "")
        return hmac.compare_digest(given.encode(), expected.encode())

    def post(self, parts, headers, body):
        if parts != ["api", "run"]:
            return json_response(404, {"error": "not found"})
        if not self.authorized(headers):
            return json_response(401, {"error": "password required"})
        try:
            req = json.loads(body or b"{}")
        except ValueError:
            return json_response(400, {"error": "bad json"})
        set_name, name = lookup(req.get("set"), req.get("problem", ""))
        part = req.get("part")
        code = req.get("code")
        if not name or part not in (None, 1, 2):
            return json_response(400, {"error": "bad set, problem or part"})
        if self.hosted and not isinstance(code, str):
            return json_response(400, {"error": "code required"})
        if isinstance(code, str) and len(code.encode()) > MAX_CODE_BYTES:
            return json_response(413, {"error": "code too large"})

        try:
            custom = parse_custom(req.get("custom"))
        except ValueError as err:
            return json_response(400, {"error": str(err)})

        hidden = bool(req.get("hidden"))
        with tempfile.TemporaryDirectory() as tmp:
            extra_tests, sources = self.write_custom(Path(tmp), set_name, name, custom, part or 2)
            if self.hosted:
                from sandbox_runner import run_tests_in_sandbox

                try:
                    results = run_tests_in_sandbox(set_name, name, code, part, hidden,
                                                   HOSTED_TIMEOUT_SECONDS, HOSTED_BUDGET_SECONDS,
                                                   extra_tests)
                except Exception as err:  # sandbox quota, auth or API errors
                    return json_response(503, {"error": f"sandbox unavailable: {type(err).__name__}"})
            else:
                solution = None
                if isinstance(code, str):
                    solution = Path(tmp) / "solution.py"
                    solution.write_text(code)
                results = run_tests(set_name, name, part, hidden, solution, extra_tests=extra_tests)
        return json_response(200, self.payload(set_name, name, results, sources))

    def write_custom(self, tmp, set_name, name, custom, part):
        """Write custom cases as TestCases; blank expected uses the local reference if any."""
        tests, sources = [], {}
        for i, (text, expected) in enumerate(custom, 1):
            in_path = tmp / f"custom-{i}.in"
            in_path.write_text(text)
            if expected.strip():
                sources[in_path.stem] = "you"
            elif not self.hosted:
                lines = reference_output(set_name, name, text, part)
                if lines is not None:
                    expected = "\n".join(lines)
                    sources[in_path.stem] = "reference"
            if in_path.stem in sources:
                in_path.with_suffix(".out").write_text(expected)
            tests.append(TestCase(in_path, part, custom=True))
        return tests, sources

    @staticmethod
    def payload(set_name, name, results, sources):
        """Results as JSON-ready dicts. Hidden tests keep their content only for the first
        failure small enough to capture (huge perf tests are skipped over); the UI shows it
        on request, like LeetCode's failing testcase."""
        first_hidden_failure = next(
            (r for r in results if r.hidden and r.status in FAILED and r.captured), None)
        items = []
        for r in results:
            item = asdict(r) | {"slow": r.slow}
            if r.custom:
                item["expectedFrom"] = sources.get(r.name)
            if r.hidden:
                item.pop("detail")
                if r is first_hidden_failure:
                    item["revealable"] = True
                else:
                    for key in ("input", "expected", "actual"):
                        item.pop(key)
            items.append(item)
        official = [r for r in results if not r.custom]
        return {
            "set": set_name,
            "problem": name,
            "results": items,
            "passed": sum(r.passed for r in official),
            "total": len(official),
        }


# ---------------------------------------------------------------- Vercel (WSGI)

_hosted_app = App(hosted=True)


def app(environ, start_response):
    """WSGI entrypoint Vercel loads from this file."""
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        length = 0
    if length > MAX_BODY_BYTES:
        status, ctype, body = json_response(413, {"error": "request too large"})
    else:
        headers = {k[5:].replace("_", "-").lower(): v for k, v in environ.items() if k.startswith("HTTP_")}
        body_in = environ["wsgi.input"].read(length) if length else b""
        full_path = environ.get("PATH_INFO", "/")
        if environ.get("QUERY_STRING"):
            full_path = f"{full_path}?{environ['QUERY_STRING']}"
        status, ctype, body = _hosted_app.handle(
            environ["REQUEST_METHOD"], full_path, headers, body_in)
    start_response(f"{status} {HTTPStatus(status).phrase}", [
        ("Content-Type", f"{ctype}; charset=utf-8"),
        ("Content-Length", str(len(body))),
        ("Cache-Control", "no-store"),
    ])
    return [body]


# ---------------------------------------------------------------- local server

_local_app = App(hosted=False)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass  # keep the terminal quiet

    def _dispatch(self):
        length = int(self.headers.get("Content-Length", 0))
        if length > MAX_BODY_BYTES:
            status, ctype, body = json_response(413, {"error": "request too large"})
        else:
            headers = {k.lower(): v for k, v in self.headers.items()}
            status, ctype, body = _local_app.handle(
                self.command, self.path, headers, self.rfile.read(length))
        self.send_response(status)
        self.send_header("Content-Type", f"{ctype}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    do_GET = do_PUT = do_POST = _dispatch


def main():
    parser = argparse.ArgumentParser(description="Local web UI for the practice problem sets.")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"Serving on http://127.0.0.1:{args.port}  (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
