# Interview Practice

A CoderPad-style coding interview workbench for practicing realistic, **two-part stdin-to-stdout Python problems** under interview conditions—complete with hidden edge-case and performance suites executed inside ephemeral **Vercel Sandbox microVMs**.

**Live site:** [interview.zikorachinedu.com](https://interview.zikorachinedu.com)

---

## Why I Built This

Most online judges test isolated single-function puzzles. Real onsite coding rounds tend to be multi-part engineering problems: you build a clean Part 1 implementation, then Part 2 introduces a realistic twist (priority queues, snapshots, cancellations, or stricter complexity bounds) while keeping Part 1 passing at scale.

Interview Practice recreates that workflow in the browser and from the CLI, without executing untrusted user code on the web server.

---

## Problem Tracks

Each problem includes a clear specification, Part 1 & Part 2 requirements, visible sample cases, and ~16 hidden tests covering edge cases and large performance constraints designed to reject naive solutions.

### Systems (`sets/systems/`)
1. **TTL Cache with Snapshots** — Key-value store with per-key expiration timestamps and point-in-time snapshots.
2. **Dependency-Aware Job Scheduler** — Task scheduling with dependency resolution and priority execution.
3. **Sliding-Window Metrics Aggregator** — High-throughput integer telemetry aggregation over rolling time windows.
4. **Indexed Table Query Engine** — In-memory relational query execution with secondary indexing.

### Algorithms (`sets/algorithms/`)
1. **Conference Room Scheduler** — Room allocation across numbered rooms with cancellations and priority waitlists.
2. **Weighted Network Routing** — Shortest-path routing with hop tie-breaking and express-edge twists.
3. **Hierarchical Route Matcher** — URL/path prefix and parameter routing with specificity rules.

---

## Architecture & Sandboxed Execution

```text
Browser (CodeMirror IDE)
   │  POST /api/run { set, problem, part, includeHidden, code, customCases }
   ▼
WSGI Server (server.py on Vercel Python runtime)
   │  Boots throwaway microVM per run (sandbox_runner.py)
   ▼
Vercel Sandbox microVM (1 vCPU · network disabled · ephemeral · 90s cap)
   │  Runs sandbox_harness.py + user solution via prelude.py
   │  Returns stdout for visible/custom tests + SHA-256 hashes for hidden tests
   ▼
WSGI Server compares hashes against expected outputs locally
   └─► Returns pass/fail timings + first small failing hidden case (behind "Reveal")
```

- **Strict isolation:** Hosted code never runs inside the web function. Each run spins up a disposable Vercel Sandbox microVM with no network access and no persistent state.
- **Zero-leak hidden tests:** Expected outputs for hidden tests never enter the sandbox VM. Inside the VM, `sandbox_harness.py` executes the submission against test inputs and returns SHA-256 digests of the outputs. The server verifies hashes and only surfaces the first small failing hidden test behind an explicit **Reveal** toggle (huge performance tests stay content-free).
- **LeetCode-style prelude:** `prelude.py` pre-imports common standard-library modules (`collections`, `heapq`, `bisect`, `itertools`, `math`, `re`, `dataclasses`, `functools`, `decimal`, etc.) so solutions can focus on logic.

---

## Features

- **CoderPad-style IDE (`web/index.html`):** CodeMirror Python editor with syntax highlighting, smart 4-space backspace, bracket matching, `Cmd/Ctrl+/` commenting, `Cmd/Ctrl+F` find-in-file, `Cmd/Ctrl+Enter` run shortcut, browser auto-save (`localStorage`), **Reset**, and **Download**.
- **Two-part execution controls:** Run **Part 1**, **Part 2**, or **Both**, with an optional **Hidden tests** toggle.
- **Testcases & Test Result tabs:** Inspect visible cases, create persistent **Custom testcases**, click **Reveal** on a failing hidden test, and promote any failed case into your custom test suite with **"Use as testcase"**.
- **Interview countdown timer:** Editable 90-minute timer (click the clock before starting to set any duration) with halfway, 15-minute, and 5-minute pacing banners.
- **Dark & Light themes:** Built-in theme toggle persisted in `localStorage`.

---

## Project Layout

```text
server.py                  Local dev server and Vercel WSGI entrypoint
web/index.html             Single-file CoderPad-style web UI (CodeMirror + marked)
run.py                     Shared local test runner (CLI + server)
prelude.py                 Launches solutions with common stdlib imports in scope
sandbox_runner.py          Orchestrates throwaway Vercel Sandbox microVM runs
sandbox_harness.py         Runs inside the microVM; hashes hidden-test outputs
timer.py                   CLI 90-minute interview countdown timer
tools/new_set.py           Scaffolds new problem tracks from a spec file
sets/<track>/
  SPEC.md                  Full track specification and grading rubric
  problems/NN-slug/        Problem README, starter solution.py, visible tests
  .hidden-tests/           Committed hidden edge-case & perf tests
  .reference/              Local reference solutions & fuzz generators (gitignored)
```

---

## Local Development

Requires Python 3.10+.

```bash
# Start the local web UI at http://127.0.0.1:8000 (runs locally, saves directly to solution.py)
python3 server.py

# Run tests from the CLI
python3 run.py 1                           # Default track (systems), problem 1, visible tests
python3 run.py 1 --part 2                  # Run Part 2 only
python3 run.py 1 --hidden                  # Include hidden edge-case and perf suites
python3 run.py 1 --set algorithms --hidden # Run a problem from the algorithms track

# Start a CLI interview countdown timer
python3 timer.py --minutes 90
```

To test the hosted Vercel Sandbox execution path locally:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
vercel env pull   # refreshes VERCEL_OIDC_TOKEN in .env.local
```

---

## Deployment

Deployed on **Vercel** using the Python WSGI preset (`vercel.json`, `requirements.txt`). Every push to `main` deploys automatically.

- **Abuse protection:** Protected in production with a Vercel firewall rate limit on `POST /api/run` (optional `PRACTICE_PASSWORD` env var can also gate access).
- **Adding new problem tracks:** Use `PROBLEM_SET_PROMPT.md` and `python3 tools/new_set.py <track> <spec-path>` to scaffold new two-part problem sets, visible tests, and hidden test harnesses.
