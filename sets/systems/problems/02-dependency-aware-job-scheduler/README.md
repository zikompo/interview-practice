# Problem 2: Dependency-Aware Job Scheduler

Manage a dynamic pool of jobs with integer priorities and prerequisite dependencies. Read commands from stdin, one per line, until EOF. Ignore empty lines. Job IDs are non-empty strings without whitespace, and every `JOB` command uses a unique ID. Priorities are integers (positive, zero, or negative). Print output only for commands that produce it.

## Part 1
- `JOB id priority`: register a new pending job `id` with integer `priority`.
- `DEP id prereq`: declare that job `id` cannot run until `prereq` is `DONE`. Both jobs already exist, dependencies never introduce a cycle, and duplicate `DEP` edges are ignored. If `prereq` is already `DONE`, it does not block `id`.
- A pending job with zero unsatisfied prerequisites is `READY`; otherwise it is `BLOCKED`.
- `NEXT`: pick the `READY` job with the highest `priority` (ties broken by lexicographically smallest `id`), mark it `DONE`, and print its `id`. If no job is `READY`, print `NONE`.
- `STATUS id`: print `READY`, `BLOCKED`, `DONE`, or `UNKNOWN`.

Input:
```
JOB build 10
JOB test 20
JOB lint 10
DEP test build
STATUS test
STATUS build
NEXT
STATUS test
NEXT
NEXT
NEXT
```
Output:
```
BLOCKED
READY
build
READY
test
lint
NONE
```

## Part 2: Priority Updates and Cascading Cancellation
- `SET_PRIORITY id new_priority`: update the priority of a pending (`READY` or `BLOCKED`) job `id` to `new_priority`. No-op if `id` is `DONE`, `CANCELLED`, or `UNKNOWN`.
- `CANCEL id`: if `id` is pending (`READY` or `BLOCKED`), mark `id` and all pending jobs that transitively depend on `id` as `CANCELLED`, and print the count of newly cancelled jobs. If `id` is `UNKNOWN`, `DONE`, or already `CANCELLED`, print `0`.
- `STATUS id` also prints `CANCELLED` for cancelled jobs.
- If `DEP id prereq` is issued when `id` is pending and `prereq` is already `CANCELLED`, then `id` and all pending jobs transitively depending on `id` become `CANCELLED` immediately (no output is printed).

Input:
```
JOB a 5
JOB b 10
JOB c 15
JOB d 1
DEP b a
DEP c b
SET_PRIORITY d 20
NEXT
CANCEL a
STATUS b
STATUS c
CANCEL a
NEXT
```
Output:
```
d
3
CANCELLED
CANCELLED
0
NONE
```

## Constraints
Up to 150,000 commands and 50,000 jobs. `NEXT` and `SET_PRIORITY` should not scan all jobs or rebuild the heap from scratch (use a priority queue with lazy invalidation). Cascading `CANCEL` should visit each cancelled job and dependency edge at most once across the entire run.
