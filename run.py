"""Test runner for the Lyft laptop practice problems.

    python3 run.py 1               # visible tests, both parts
    python3 run.py 1 --part 2      # visible tests, Part 2 only
    python3 run.py 1 --hidden      # visible + hidden tests (hidden show name and status only)

Each solution is run with LYFT_PART=1 or 2 in its environment, matching the part
the test belongs to. You can ignore it, or branch on it when a later part changes
the output format (problem 6).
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
PROBLEMS_DIR = ROOT / "problems"
HIDDEN_DIR = ROOT / ".hidden-tests"

SLOW_SECONDS = 2.0
TIMEOUT_SECONDS = 10.0
MAX_DIFF_LINES = 15
MAX_STDERR_LINES = 8


@dataclass
class Result:
    name: str
    part: int
    hidden: bool
    status: str  # PASS, FAIL, CRASH, TIMEOUT
    seconds: float
    detail: str = ""  # diff or stderr tail; always empty for hidden tests

    @property
    def slow(self):
        return self.seconds > SLOW_SECONDS

    @property
    def passed(self):
        return self.status == "PASS"


def list_problems():
    return sorted(p.name for p in PROBLEMS_DIR.iterdir() if p.is_dir() and p.name[:2].isdigit())


def resolve_problem(ident):
    """Map '1', '01' or '01-transactional-kv' to the problem directory name."""
    ident = str(ident).strip()
    for name in list_problems():
        if name == ident or (ident.isdigit() and int(name[:2]) == int(ident)):
            return name
    raise ValueError(f"No problem matching {ident!r}. Choose from: {', '.join(list_problems())}")


def normalize(text):
    lines = [line.rstrip() for line in text.splitlines()]
    while lines and not lines[-1]:
        lines.pop()
    return lines


def run_one(solution, in_path, part, hidden):
    expected = normalize(in_path.with_suffix(".out").read_text())
    env = {**os.environ, "LYFT_PART": str(part)}
    start = time.perf_counter()
    try:
        with in_path.open("rb") as stdin:
            proc = subprocess.run(
                [sys.executable, str(solution)],
                stdin=stdin,
                capture_output=True,
                timeout=TIMEOUT_SECONDS,
                env=env,
                cwd=solution.parent,
            )
    except subprocess.TimeoutExpired:
        return Result(in_path.stem, part, hidden, "TIMEOUT", time.perf_counter() - start)
    seconds = time.perf_counter() - start

    if proc.returncode != 0:
        stderr = proc.stderr.decode(errors="replace").strip().splitlines()
        detail = "" if hidden else "\n".join(stderr[-MAX_STDERR_LINES:])
        return Result(in_path.stem, part, hidden, "CRASH", seconds, detail)

    actual = normalize(proc.stdout.decode(errors="replace"))
    if actual == expected:
        return Result(in_path.stem, part, hidden, "PASS", seconds)

    detail = ""
    if not hidden:
        diff = list(difflib.unified_diff(expected, actual, "expected", "actual", lineterm="", n=1))
        if len(diff) > MAX_DIFF_LINES:
            diff = diff[:MAX_DIFF_LINES] + [f"... ({len(diff) - MAX_DIFF_LINES} more diff lines)"]
        detail = "\n".join(diff)
    return Result(in_path.stem, part, hidden, "FAIL", seconds, detail)


def run_tests(problem, part=None, hidden=False, solution=None):
    """Run a problem's tests and return a list of Result. part=None means both parts."""
    name = resolve_problem(problem)
    solution = Path(solution).resolve() if solution else PROBLEMS_DIR / name / "solution.py"
    parts = [part] if part else [1, 2]

    suites = []
    for p in parts:
        suites.append((PROBLEMS_DIR / name / "tests" / f"part{p}", p, False))
        if hidden:
            suites.append((HIDDEN_DIR / name / f"part{p}", p, True))

    results = []
    for directory, p, is_hidden in suites:
        for in_path in sorted(directory.glob("*.in")):
            results.append(run_one(solution, in_path, p, is_hidden))
    return results


def print_report(name, results):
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
    print(f"\n{name}: {passed}/{len(results)} passed")
    if any(r.slow for r in results):
        print(f"Some tests took over {SLOW_SECONDS:.0f}s (SLOW).")


def main():
    parser = argparse.ArgumentParser(description="Run a practice problem's tests.")
    parser.add_argument("problem", help="problem number, e.g. 1")
    parser.add_argument("--part", type=int, choices=[1, 2], help="run only this part")
    parser.add_argument("--hidden", action="store_true", help="also run hidden tests")
    parser.add_argument("--solution", help=argparse.SUPPRESS)  # harness self-check only
    args = parser.parse_args()

    try:
        name = resolve_problem(args.problem)
    except ValueError as err:
        parser.error(str(err))
    results = run_tests(name, args.part, args.hidden, args.solution)
    if not results:
        print("No tests found.")
        sys.exit(1)
    print_report(name, results)
    sys.exit(0 if all(r.passed for r in results) else 1)


if __name__ == "__main__":
    main()
