# Lyft laptop interview practice

Practice environment for Lyft's 90-minute laptop round (stdin to stdout, Python).
The full problem set and format notes are in `LYFT_LAPTOP_PRACTICE.md`.

## Standing rules
- Never write or edit my `solution.py` files unless I explicitly ask.
- No hints unless I say "hint", and then give the smallest useful nudge.
- When I say "review N", grade my problem N solution with Lyft's rubric:
  - Correctness 45%: run visible and hidden tests (`python3 run.py N --hidden`).
  - Clean Code 35%: structure, naming, functions/classes, comments.
  - Performance 20%: complexity vs. the problem's stated constraints.
  Give a score out of 100 and the top 3 fixes, without rewriting my code.
- When I say "reset N", restore problem N's `solution.py` to the stub below.
- Never show me the contents of `.reference/` (reference solutions) or `.hidden-tests/`
  unless I ask. When reporting hidden test results, give names and PASS/FAIL only.

## Layout
```
run.py                 test runner (run_tests() is shared with server.py)
timer.py               90-minute countdown
server.py, web/        local CoderPad-style UI (editor, README, results, timer)
problems/NN-slug/      README.md, solution.py (mine), tests/part{1,2}/*.in|*.out
.reference/            reference solutions + build_hidden.py (gitignored)
.hidden-tests/         hidden tests per problem/part (gitignored)
```
Problems: 01-transactional-kv, 02-versioned-kv, 03-autocomplete, 04-rate-limiter,
05-driver-earnings, 06-nearest-driver.

## Commands
`python` is not on PATH here; use `python3`.
```
python3 timer.py                   # 90-minute countdown
python3 run.py 1                   # visible tests, both parts
python3 run.py 1 --part 2          # one part
python3 run.py 1 --hidden          # plus hidden tests
python3 server.py                  # web UI at http://127.0.0.1:8000 (edits save to solution.py)
python3 .reference/build_hidden.py # regenerate hidden tests (verifies references first)
```
The runner sets `LYFT_PART=1` or `2` in the solution's environment. Solutions can
ignore it; problem 6's Part 2 changes the output format for the same input, so a
problem 6 solution can branch on it to keep both parts passing.

## Stub template (for "reset N")
```python
import sys


def main():
    lines = sys.stdin.read().splitlines()
    # TODO


if __name__ == "__main__":
    main()
```
