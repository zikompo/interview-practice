# Interview practice

Practice environment for company coding rounds (stdin to stdout, Python). Each company is a
problem set under `sets/<name>/`; Lyft (`sets/lyft/`, the default) is the original. Its
full problem set and format notes are in `sets/lyft/SPEC.md`.

## Standing rules
- Never write or edit my `solution.py` files unless I explicitly ask.
- No hints unless I say "hint", and then give the smallest useful nudge.
- When I say "review N" (Lyft) or "review <set> N", grade my solution with the rubric
  from that set's SPEC.md (Lyft: Correctness 45%, Clean Code 35%, Performance 20%):
  - Correctness: run visible and hidden tests (`python3 run.py N --set <set> --hidden`).
  - Clean Code: structure, naming, functions/classes, comments.
  - Performance: complexity vs. the problem's stated constraints.
  Give a score out of 100 and the top 3 fixes, without rewriting my code.
  If I practiced on the hosted site, my code is in the browser; ask me to download it
  (Download button) or paste it, then review that.
- When I say "reset N" or "reset <set> N", restore that `solution.py` to the stub below.
- Never show me the contents of any `.reference/` (reference solutions) or `.hidden-tests/`
  unless I ask. When reporting hidden test results, give names and PASS/FAIL only.

## Adding a company: "add set <name> from <spec path>"
The spec comes from `PROBLEM_SET_PROMPT.md`. Steps:
1. Read the spec. Check each example by hand. If an example looks wrong or a rule is
   ambiguous, ask me before changing anything.
2. `python3 tools/new_set.py <name> <spec path>` creates the READMEs, stubs and visible tests.
3. Write a reference solution per problem as `sets/<name>/.reference/<problem-dir>.py`
   (e.g. `01-transactional-kv.py`; the web UI uses it to fill blank expected outputs on
   custom testcases when running locally), and a
   `build_hidden.py` modeled on `sets/lyft/.reference/build_hidden.py`. It should:
   - check each reference against the visible tests;
   - fuzz each reference against a brute-force model;
   - check that Part 1 tests give the same output under Part 2 semantics;
   - write about 8 hidden tests per part, including edge cases and one perf test at the
     constraint size.
   Make sure each perf test rejects the naive approach (it should go over 2s).
4. Verify with `python3 run.py N --set <name> --hidden --solution <reference>` for every
   problem, then run against the stubs. Report counts only, never test contents.

## Layout
```
run.py                   test runner (run_tests() is shared with server.py)
timer.py                 90-minute countdown
server.py, web/          CoderPad-style UI: local server, and the WSGI `app` Vercel runs
sandbox_runner.py        hosted runs: executes code in a Vercel Sandbox VM
sandbox_harness.py       runs inside the VM; returns hashes for hidden tests
vercel.json, requirements.txt   Vercel config (python preset) and vercel-sandbox pin
tools/new_set.py         spec -> sets/<name>/ scaffold
PROBLEM_SET_PROMPT.md    prompt for generating a new company's spec
sets/<name>/SPEC.md      the problem set
sets/<name>/problems/NN-slug/   README.md, solution.py (mine), tests/part{1,2}/*.in|*.out
sets/<name>/.reference/  reference solutions + build_hidden.py (gitignored)
sets/<name>/.hidden-tests/      hidden tests (committed; honor system, I don't open them)
```

## Web UI features
- Editor: Backspace in leading whitespace jumps back one indent level; Ctrl/Cmd+F opens a
  find window (Enter/Shift+Enter or Cmd+G to step, Esc to close, Aa for match case).
- Results pane has LeetCode-style Testcases and Test Result tabs. Custom testcases (with
  an optional expected output) are saved per problem in the browser and run with every
  Run as Part 2 (or the selected part). A blank expected output is filled from the local
  reference solution when there is one, otherwise the case just shows your output (RAN).
  Failed cases, including a revealed hidden test, have "Use as testcase".

## Commands
`python` is not on PATH here; use `python3`.
```
python3 timer.py                       # 90-minute countdown (--minutes 60 for another length;
                                       # in the web UI, click the clock before starting)
python3 run.py 1                       # Lyft problem 1, visible tests, both parts
python3 run.py 1 --part 2              # one part
python3 run.py 1 --hidden              # plus hidden tests
python3 run.py 2 --set stripe          # another set
python3 server.py                      # web UI at http://127.0.0.1:8000 (saves to solution.py)
python3 sets/lyft/.reference/build_hidden.py   # regenerate Lyft hidden tests
git push                               # deploy: pushes to main auto-deploy to production
```
The runner sets `PRACTICE_PART=1` or `2` in the solution's environment. Solutions can
ignore it. Lyft problem 6's Part 2 changes the output format for the same input, so a
problem 6 solution can branch on it to keep both parts passing.

## Deployment
- Vercel project `zikompos-projects/interview-practice`. The hosted site is
  interview.zikorachinedu.com, also at interview-practice-hazel.vercel.app.
- Vercel loads the WSGI `app` from the root `server.py` (`"framework": "python"`). Don't
  add an `api/` folder: new Vercel projects don't detect file-based Python functions.
- Deploys come from GitHub: the project is connected to `zikompo/lyft_practice` (private),
  and every push to `main` deploys to production. Hidden tests are committed, so git builds
  include them. `vercel deploy --prod` from this machine also works.
- Reference solutions stay local (`.reference/` is gitignored and in `.vercelignore`). After
  regenerating hidden tests with `build_hidden.py`, commit the changed `.hidden-tests/`.
- Hosted runs never execute inside the function. `sandbox_runner.py` boots a throwaway
  Vercel Sandbox microVM per run: 1 vCPU, network blocked, not persistent, 90s limit.
  Only the code and test *inputs* go in. Expected outputs stay in the function, and the
  VM returns sha256 hashes for hidden tests. Like LeetCode, the reply includes the first
  failing hidden test that's small enough to capture (huge perf tests are skipped over),
  and the UI shows it only when I click Reveal; every other hidden test stays content-free.
- The site is open (no password). Abuse protection comes from a Vercel firewall rule,
  "Rate limit test runs": 60 POST /api/run per IP per 10 min. Optionally set
  `PRACTICE_PASSWORD` (Production) to require a password again; unset means open.
- Hobby Sandbox quota: 5 CPU-hrs, 5,000 creations a month (one per Run). Exceeding it
  pauses sandbox creation (runs return 503) for up to 30 days; nothing is ever charged.
- To test the sandbox path locally: `vercel env pull` (refreshes `VERCEL_OIDC_TOKEN` in
  `.env.local`, valid ~12h), then use a venv with `pip install -r requirements.txt`.
- After deploying, check with `curl` (this Mac's python.org Python has no CA certificates).

## Stub template (for "reset")
```python
# Common imports, ready to use. Delete the ones you don't need before you call it done.
import bisect
import heapq
import itertools
import math
import re
import sys
from collections import Counter, OrderedDict, defaultdict, deque
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from functools import cache, lru_cache, reduce


def main():
    lines = sys.stdin.read().splitlines()
    # TODO


if __name__ == "__main__":
    main()
```
