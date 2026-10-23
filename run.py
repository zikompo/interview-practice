"""Test runner for the interview practice problem sets.

    python3 run.py 1                     # Lyft (default set), visible tests, both parts
    python3 run.py 1 --part 2            # visible tests, Part 2 only
    python3 run.py 1 --hidden            # visible + hidden tests (hidden show name and status only)
    python3 run.py 3 --set stripe        # another company's set under sets/

Each solution is run with PRACTICE_PART=1 or 2 in its environment, matching the
part the test belongs to. You can ignore it, or branch on it when a later part
changes the output format (Lyft problem 6).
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
DEFAULT_SET = os.environ.get("PRACTICE_SET", "lyft")

SLOW_SECONDS = 2.0
TIMEOUT_SECONDS = float(os.environ.get("PRACTICE_TIMEOUT", "10"))
MAX_DIFF_LINES = 15
MAX_STDERR_LINES = 8
MAX_SHOWN_CHARS = 20_000  # input/output/expected returned per visible test


@dataclass
class Result:
    name: str
    part: int
    hidden: bool
    status: str  # PASS, FAIL, CRASH, TIMEOUT, SKIPPED
    seconds: float
    detail: str = ""  # diff or stderr tail; always empty for hidden tests
    # Visible tests only (always empty for hidden): the test input, the expected output,
    # and what the solution printed, each normalized and truncated to MAX_SHOWN_CHARS.
    input: str = ""
    expected: str = ""
    actual: str = ""

    @property
    def slow(self):
        return self.seconds > SLOW_SECONDS

    @property
    def passed(self):
        return self.status == "PASS"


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
    """Map '1', '01' or '01-transactional-kv' to the problem directory name."""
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


def shown(in_path, expected_lines, actual_lines):
    """Input/expected/actual fields for a visible test result."""
    return {
        "input": in_path.read_text()[:MAX_SHOWN_CHARS],
        "expected": "\n".join(expected_lines)[:MAX_SHOWN_CHARS],
        "actual": "\n".join(actual_lines)[:MAX_SHOWN_CHARS],
    }


def diff_detail(expected, actual):
    """Short unified diff between expected and actual normalized lines."""
    diff = list(difflib.unified_diff(expected, actual, "expected", "actual", lineterm="", n=1))
    if len(diff) > MAX_DIFF_LINES:
        diff = diff[:MAX_DIFF_LINES] + [f"... ({len(diff) - MAX_DIFF_LINES} more diff lines)"]
    return "\n".join(diff)


def run_one(solution, in_path, part, hidden, timeout=TIMEOUT_SECONDS):
    expected = normalize(in_path.with_suffix(".out").read_text())
    start = time.perf_counter()
    try:
        with in_path.open("rb") as stdin:
            proc = subprocess.run(
                [sys.executable, str(solution)],
                stdin=stdin,
                capture_output=True,
                timeout=timeout,
                env=solution_env(part),
                cwd=solution.parent,
            )
    except subprocess.TimeoutExpired:
        extra = {} if hidden else shown(in_path, expected, [])
        return Result(in_path.stem, part, hidden, "TIMEOUT", time.perf_counter() - start, **extra)
    seconds = time.perf_counter() - start
    actual = normalize(proc.stdout.decode(errors="replace"))
    extra = {} if hidden else shown(in_path, expected, actual)

    if proc.returncode != 0:
        stderr = proc.stderr.decode(errors="replace").strip().splitlines()
        detail = "" if hidden else "\n".join(stderr[-MAX_STDERR_LINES:])
        return Result(in_path.stem, part, hidden, "CRASH", seconds, detail, **extra)
    if actual == expected:
        return Result(in_path.stem, part, hidden, "PASS", seconds, **extra)
    detail = "" if hidden else diff_detail(expected, actual)
    return Result(in_path.stem, part, hidden, "FAIL", seconds, detail, **extra)


def collect_tests(set_name, problem, part=None, hidden=False):
    """Return [(in_path, part, is_hidden)] in run order. part=None means both parts."""
    name = resolve_problem(set_name, problem)
    tests = []
    for p in [part] if part else [1, 2]:
        suites = [(problems_dir(set_name) / name / "tests" / f"part{p}", False)]
        if hidden:
            suites.append((hidden_dir(set_name) / name / f"part{p}", True))
        for directory, is_hidden in suites:
            tests += [(in_path, p, is_hidden) for in_path in sorted(directory.glob("*.in"))]
    return tests


def run_tests(set_name, problem, part=None, hidden=False, solution=None, budget=None,
              timeout=TIMEOUT_SECONDS):
    """Run a problem's tests locally and return a list of Result.

    budget: optional total seconds; tests that would start after it are SKIPPED.
    """
    name = resolve_problem(set_name, problem)
    solution = Path(solution).resolve() if solution else problems_dir(set_name) / name / "solution.py"
    results = []
    start = time.perf_counter()
    for in_path, p, is_hidden in collect_tests(set_name, name, part, hidden):
        if budget and time.perf_counter() - start > budget:
            results.append(Result(in_path.stem, p, is_hidden, "SKIPPED", 0.0))
            continue
        results.append(run_one(solution, in_path, p, is_hidden, timeout))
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
