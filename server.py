"""Local CoderPad-style web UI for the practice problems.

    python3 server.py              # then open http://127.0.0.1:8000
    python3 server.py --port 9000

Serves web/index.html, loads and saves problems/NN-slug/solution.py, and runs tests
through run.py's run_tests(), so results always match the command line. Hidden
tests return only name, status and runtime. Binds to 127.0.0.1 only.
"""
import argparse
import json
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from run import PROBLEMS_DIR, list_problems, resolve_problem, run_tests

WEB_DIR = Path(__file__).resolve().parent / "web"
STATIC_TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript"}


def problem_title(name):
    first = (PROBLEMS_DIR / name / "README.md").read_text().splitlines()[0]
    return first.lstrip("# ").strip()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass  # keep the terminal quiet

    def _send(self, status, body, content_type="application/json"):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _json(self, status, obj):
        self._send(status, json.dumps(obj))

    def _body(self):
        length = int(self.headers.get("Content-Length", 0))
        return self.rfile.read(length).decode()

    def _problem(self, ident):
        """Resolve a URL problem id against the real directory list (no path traversal)."""
        try:
            return resolve_problem(ident)
        except ValueError:
            return None

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/api/problems":
            return self._json(200, [{"id": n, "title": problem_title(n)} for n in list_problems()])
        if path.startswith("/api/problem/"):
            name = self._problem(path.removeprefix("/api/problem/"))
            if not name:
                return self._json(404, {"error": "unknown problem"})
            pdir = PROBLEMS_DIR / name
            return self._json(200, {
                "id": name,
                "title": problem_title(name),
                "readme": (pdir / "README.md").read_text(),
                "solution": (pdir / "solution.py").read_text(),
            })
        filename = "index.html" if path == "/" else path.lstrip("/")
        target = (WEB_DIR / filename).resolve()
        if target.parent == WEB_DIR and target.is_file() and target.suffix in STATIC_TYPES:
            return self._send(200, target.read_bytes(), STATIC_TYPES[target.suffix])
        self._json(404, {"error": "not found"})

    def do_PUT(self):
        path = self.path.split("?")[0]
        if path.startswith("/api/problem/") and path.endswith("/solution"):
            name = self._problem(path.removeprefix("/api/problem/").removesuffix("/solution"))
            if not name:
                return self._json(404, {"error": "unknown problem"})
            (PROBLEMS_DIR / name / "solution.py").write_text(self._body())
            return self._json(200, {"saved": True})
        self._json(404, {"error": "not found"})

    def do_POST(self):
        if self.path.split("?")[0] != "/api/run":
            return self._json(404, {"error": "not found"})
        try:
            req = json.loads(self._body() or "{}")
        except json.JSONDecodeError:
            return self._json(400, {"error": "bad json"})
        name = self._problem(req.get("problem", ""))
        part = req.get("part")
        if not name or part not in (None, 1, 2):
            return self._json(400, {"error": "bad problem or part"})
        results = run_tests(name, part, bool(req.get("hidden")))
        payload = []
        for r in results:
            item = asdict(r) | {"slow": r.slow}
            if r.hidden:
                item.pop("detail")
            payload.append(item)
        self._json(200, {
            "problem": name,
            "results": payload,
            "passed": sum(r.passed for r in results),
            "total": len(results),
        })


def main():
    parser = argparse.ArgumentParser(description="Local web UI for the practice problems.")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"Serving on http://127.0.0.1:{args.port}  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
