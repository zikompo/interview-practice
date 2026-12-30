"""Test runner for the interview practice problem sets.

    python3 run.py 1                     # Systems (default set), visible tests, both parts
    python3 run.py 1 --part 2            # visible tests, Part 2 only
    python3 run.py 1 --hidden            # visible + hidden tests (hidden show name and status only)
    python3 run.py 2 --set algorithms    # another problem set under sets/

Each solution is run with PRACTICE_PART=1 or 2 in its environment, matching the
part the test belongs to. Solutions can ignore it, or branch on it when a later part
changes the output format.
"""
import argparse
import difflib
import os
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SETS_DIR = ROOT / "sets"
PRELUDE = ROOT / "prelude.py"  # runs solutions with common imports in scope
DEFAULT_SET = os.environ.get("PRACTICE_SET", "systems")

STUB = '''import sys


def main():
    lines = sys.stdin.read().splitlines()
    # TODO


if __name__ == "__main__":
    main()
'''

SLOW_SECONDS = 2.0
TIMEOUT_SECONDS = float(os.environ.get("PRACTICE_TIMEOUT", "10"))
MAX_DIFF_LINES = 15
MAX_STDERR_LINES = 8
MAX_SHOWN_CHARS = 20_000  # input/output/expected returned per test (hidden: only if small)


@dataclass
class Result:
    name: str
    part: int
    hidden: bool
    status: str  # PASS, FAIL, CRASH, TIMEOUT, SKIPPED, or RAN (custom case, no expected)
    seconds: float
    detail: str = ""  # diff or stderr tail; always empty for hidden tests
    # The test input, the expected output and what the solution printed, normalized and
    # truncated to MAX_SHOWN_CHARS. Filled for visible and custom tests, and for hidden
    # tests whose input fits in MAX_SHOWN_CHARS (the server strips those before replying,
    # except the first failure it lets the UI reveal). The CLI never prints them.
    input: str = ""
    expected: str = ""
    actual: str = ""
    captured: bool = False  # whether input/expected/actual above were filled in
    custom: bool = False

    @property
    def slow(self):
        return self.seconds > SLOW_SECONDS

    @property
    def passed(self):
        return self.status == "PASS"


@dataclass
class TestCase:
    in_path: Path  # the expected output, if known, is in_path with an .out suffix
    part: int
    hidden: bool = False
    custom: bool = False

    def expected_lines(self):
        out_path = self.in_path.with_suffix(".out")
        return normalize(out_path.read_text()) if out_path.exists() else None

    def showable(self):
        return not self.hidden or self.in_path.stat().st_size <= MAX_SHOWN_CHARS


def list_sets():
    return sorted(p.name for p in SETS_DIR.iterdir() if (p / "problems").is_dir())


def resolve_set(name):
    name = str(name or DEFAULT_SET).strip().lower()
    if name not in list_sets():
        raise ValueError(f"No problem set {name!r}. Choose from: {', '.join(list_sets())}")
    return name


def problems_dir(set_name):
    return SETS_DIR / set_name / "problems"


def hidden_dir(set_name):
    return SETS_DIR / set_name / ".hidden-tests"


def list_problems(set_name):
    pdir = problems_dir(set_name)
    return sorted(p.name for p in pdir.iterdir() if p.is_dir() and p.name[:2].isdigit())


def resolve_problem(set_name, ident):
    """Map '1', '01' or '01-ttl-cache-snapshots' to the problem directory name."""
    ident = str(ident).strip()
    for name in list_problems(set_name):
        if name == ident or (ident.isdigit() and int(name[:2]) == int(ident)):
            return name
    choices = ", ".join(list_problems(set_name))
    raise ValueError(f"No problem matching {ident!r} in {set_name}. Choose from: {choices}")


def normalize(text):
    lines = [line.rstrip() for line in text.splitlines()]
    while lines and not lines[-1]:
        lines.pop()
    return lines


def solution_env(part):
    """Minimal environment for a solution run: no server settings or secrets leak in."""
    env = {"PRACTICE_PART": str(part), "PATH": os.environ.get("PATH", "/usr/bin:/bin")}
    for key in ("LANG", "LC_ALL", "SYSTEMROOT", "HOME"):
        if key in os.environ:
            env[key] = os.environ[key]
    return env


def shown(test, expected_lines, actual_lines):
    """Input/expected/actual fields for a result, or {} when the test isn't showable."""
    if not test.showable():
        return {}
    return {
        "input": test.in_path.read_text()[:MAX_SHOWN_CHARS],
        "expected": "\n".join(expected_lines or [])[:MAX_SHOWN_CHARS],
        "actual": "\n".join(actual_lines)[:MAX_SHOWN_CHARS],
        "captured": True,
        "custom": test.custom,
    }


def diff_detail(expected, actual):
    """Short unified diff between expected and actual normalized lines."""
    diff = list(difflib.unified_diff(expected, actual, "expected", "actual", lineterm="", n=1))
    if len(diff) > MAX_DIFF_LINES:
        diff = diff[:MAX_DIFF_LINES] + [f"... ({len(diff) - MAX_DIFF_LINES} more diff lines)"]
    return "\n".join(diff)


def judge(test, returncode, actual, stderr, seconds):
    """Turn one finished run into a Result. returncode None means it timed out."""
    expected = test.expected_lines()
    extra = shown(test, expected, actual)
    name, part, hidden = test.in_path.stem, test.part, test.hidden
    if returncode is None:
        return Result(name, part, hidden, "TIMEOUT", seconds, **extra)
    if returncode != 0:
        detail = "" if hidden else "\n".join(stderr.strip().splitlines()[-MAX_STDERR_LINES:])
        return Result(name, part, hidden, "CRASH", seconds, detail, **extra)
    if expected is None:
        return Result(name, part, hidden, "RAN", seconds, **extra)
    if actual == expected:
        return Result(name, part, hidden, "PASS", seconds, **extra)
    detail = "" if hidden else diff_detail(expected, actual)
    return Result(name, part, hidden, "FAIL", seconds, detail, **extra)


def run_one(solution, test, timeout=TIMEOUT_SECONDS):
    start = time.perf_counter()
    try:
        with test.in_path.open("rb") as stdin:
            proc = subprocess.run(
                [sys.executable, str(PRELUDE), str(solution)],
                stdin=stdin,
                capture_output=True,
                timeout=timeout,
                env=solution_env(test.part),
                cwd=solution.parent,
            )
    except subprocess.TimeoutExpired:
        return judge(test, None, [], "", time.perf_counter() - start)
    actual = normalize(proc.stdout.decode(errors="replace"))
    stderr = proc.stderr.decode(errors="replace")
    return judge(test, proc.returncode, actual, stderr, time.perf_counter() - start)


def collect_tests(set_name, problem, part=None, hidden=False):
    """Return the problem's TestCases in run order. part=None means both parts."""
    name = resolve_problem(set_name, problem)
    tests = []
    for p in [part] if part else [1, 2]:
        suites = [(problems_dir(set_name) / name / "tests" / f"part{p}", False)]
        if hidden:
            suites.append((hidden_dir(set_name) / name / f"part{p}", True))
        for directory, is_hidden in suites:
            tests += [TestCase(in_path, p, is_hidden) for in_path in sorted(directory.glob("*.in"))]
    return tests


def reference_path(set_name, problem):
    """The local reference solution for a problem, or None (references aren't deployed)."""
    path = SETS_DIR / set_name / ".reference" / f"{resolve_problem(set_name, problem)}.py"
    return path if path.exists() else None


def reference_output(set_name, problem, input_text, part, timeout=TIMEOUT_SECONDS):
    """Run the reference solution on input_text; return its normalized output or None."""
    path = reference_path(set_name, problem)
    if not path:
        return None
    try:
        proc = subprocess.run([sys.executable, str(path)], input=input_text.encode(),
                              capture_output=True, timeout=timeout, env=solution_env(part))
    except subprocess.TimeoutExpired:
        return None
    return normalize(proc.stdout.decode(errors="replace")) if proc.returncode == 0 else None


def run_tests(set_name, problem, part=None, hidden=False, solution=None, budget=None,
              timeout=TIMEOUT_SECONDS, extra_tests=()):
    """Run a problem's tests (plus any extra custom TestCases) locally; return Results.

    budget: optional total seconds; tests that would start after it are SKIPPED.
    """
    name = resolve_problem(set_name, problem)
    solution = Path(solution).resolve() if solution else problems_dir(set_name) / name / "solution.py"
    results = []
    start = time.perf_counter()
    for test in collect_tests(set_name, name, part, hidden) + list(extra_tests):
        if budget and time.perf_counter() - start > budget:
            results.append(Result(test.in_path.stem, test.part, test.hidden, "SKIPPED", 0.0,
                                  custom=test.custom))
            continue
        results.append(run_one(solution, test, timeout))
    return results


def print_report(label, results):
    current = None
    for r in results:
        group = (r.part, r.hidden)
        if group != current:
            current = group
            print(f"\n== Part {r.part} {'hidden' if r.hidden else 'visible'} ==")
        slow = "  SLOW" if r.slow else ""
        print(f"  {r.status:<7} {r.name:<36} {r.seconds:6.2f}s{slow}")
        if r.detail:
            for line in r.detail.splitlines():
                print(f"      {line}")

    passed = sum(r.passed for r in results)
    print(f"\n{label}: {passed}/{len(results)} passed")
    if any(r.slow for r in results):
        print(f"Some tests took over {SLOW_SECONDS:.0f}s (SLOW).")


def main():
    parser = argparse.ArgumentParser(description="Run a practice problem's tests.")
    parser.add_argument("problem", help="problem number, e.g. 1")
    parser.add_argument("--set", default=DEFAULT_SET, help=f"problem set under sets/ (default {DEFAULT_SET})")
    parser.add_argument("--part", type=int, choices=[1, 2], help="run only this part")
    parser.add_argument("--hidden", action="store_true", help="also run hidden tests")
    parser.add_argument("--solution", help=argparse.SUPPRESS)  # harness self-check only
    args = parser.parse_args()

    try:
        set_name = resolve_set(args.set)
        name = resolve_problem(set_name, args.problem)
    except ValueError as err:
        parser.error(str(err))
    results = run_tests(set_name, name, args.part, args.hidden, args.solution)
    if not results:
        print("No tests found.")
        sys.exit(1)
    print_report(f"{set_name}/{name}", results)
    sys.exit(0 if all(r.passed for r in results) else 1)


if __name__ == "__main__":
    main()
