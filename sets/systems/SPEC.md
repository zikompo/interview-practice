# Systems & Data Structures Practice

## Format

- 90 minutes, Python (stdlib only; common imports are preloaded).
- Read input from **stdin**, write output to **stdout**. Never hardcode file paths.
- Grading: Correctness 45%, Clean Code 35%, Performance 20%.
- Work order: get Part 1 passing, keep your data structures clean, then extend to Part 2 without breaking Part 1.

---

## Problem 1: TTL Cache with Snapshots

Build an in-memory key-value cache with per-key expiration times and point-in-time snapshots. Read commands from stdin, one per line, until EOF. Ignore empty lines. Timestamps `t` are non-negative integers and are non-decreasing across the input. Keys, values, and snapshot names are non-empty strings without whitespace. Print output only for commands that produce it.

### Part 1
- `SET t key value ttl`: store `key -> value` at timestamp `t` with integer lifetime `ttl` (`ttl >= 1`). The key is alive for timestamps in `[t, t + ttl)` — alive at `t`, expired at `t + ttl` and later. Overwriting an existing key replaces both its value and expiration time.
- `GET t key`: print the value if `key` exists and is alive at `t`, otherwise print `NULL`.
- `DELETE t key`: remove `key` if present and alive at `t` (no-op otherwise).
- `TTL t key`: print the remaining lifetime `expires_at - t` as an integer if `key` is alive at `t`, otherwise print `-1`.
- `COUNT t`: print the number of keys currently alive at timestamp `t`.

Input:
```
SET 0 a apple 10
SET 3 b banana 5
COUNT 3
TTL 3 a
GET 7 b
GET 8 b
TTL 8 b
COUNT 8
SET 9 a apricot 4
TTL 10 a
DELETE 11 a
GET 11 a
COUNT 11
```
Output:
```
2
7
banana
NULL
-1
1
3
NULL
0
```

### Part 2: Point-in-Time Snapshots
- `SNAPSHOT t name`: save a read-only snapshot named `name` capturing the exact set of keys alive at timestamp `t` and their values. If `name` was already used, overwrite it. When multiple commands share timestamp `t`, `SNAPSHOT` reflects all preceding commands and none of the following ones.
- `GET_SNAP name key`: print the value of `key` in snapshot `name`, or `NULL` if `name` does not exist or `key` was absent or expired when `name` was taken.
- `COUNT_SNAP name`: print the number of live keys in snapshot `name`, or `0` if `name` does not exist.

Input:
```
SET 1 a v1 10
SET 1 b v2 4
SNAPSHOT 1 s1
SET 1 a v3 10
GET_SNAP s1 a
GET 1 a
SNAPSHOT 5 s2
COUNT_SNAP s1
COUNT_SNAP s2
GET_SNAP s2 b
DELETE 6 a
GET_SNAP s2 a
GET_SNAP missing a
COUNT_SNAP missing
```
Output:
```
v1
v3
2
1
NULL
v3
NULL
0
```

### Constraints
Up to 150,000 commands and 50,000 distinct keys. `COUNT` should not scan every key (use lazy expiration with a min-heap). `SNAPSHOT` should not copy the entire store; aim for O(1) amortized snapshots and O(log N) `GET_SNAP`.

---

## Problem 2: Dependency-Aware Job Scheduler

Manage a dynamic pool of jobs with integer priorities and prerequisite dependencies. Read commands from stdin, one per line, until EOF. Ignore empty lines. Job IDs are non-empty strings without whitespace, and every `JOB` command uses a unique ID. Priorities are integers (positive, zero, or negative). Print output only for commands that produce it.

### Part 1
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

### Part 2: Priority Updates and Cascading Cancellation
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

### Constraints
Up to 150,000 commands and 50,000 jobs. `NEXT` and `SET_PRIORITY` should not scan all jobs or rebuild the heap from scratch (use a priority queue with lazy invalidation). Cascading `CANCEL` should visit each cancelled job and dependency edge at most once across the entire run.

---

## Problem 3: Sliding-Window Metrics Aggregator

Aggregate integer telemetry streams per metric over a sliding time window. The first non-empty line contains a positive integer `W`, the window size. Remaining non-empty lines are commands with non-negative, non-decreasing integer timestamps `t`. Metric names are non-empty strings without whitespace, and values are signed integers. Print output only for query commands.

### Part 1
- `EMIT t metric value`: record an integer measurement `value` for `metric` at timestamp `t`.
- `STATS t metric`: considering all events for `metric` with timestamp `ts` in the half-open window `(t - W, t]` (strictly greater than `t - W`, less than or equal to `t`), print `count sum min max` separated by single spaces. If `metric` has no events in `(t - W, t]`, print `0 0 - -`.

Input:
```
5
EMIT 1 cpu 40
EMIT 3 cpu 10
EMIT 4 cpu 30
STATS 4 cpu
STATS 6 cpu
EMIT 6 cpu 20
STATS 6 cpu
STATS 11 cpu
```
Output:
```
3 80 10 40
2 40 10 30
3 60 10 30
0 0 - -
```

### Part 2: Top-K Active Metrics
- `TOP t k`: consider all **active** metrics at timestamp `t` — those with at least one event in `(t - W, t]` (even if their windowed sum is `0` or negative). Print up to `k` (`k >= 1`) active metrics ordered by descending windowed `sum`, breaking ties by lexicographically smaller metric name. Format each entry as `metric:sum`, separated by single spaces on one line. If no metric is active at `t`, print `NONE`.

Input:
```
5
EMIT 1 mem 50
EMIT 2 cpu 30
EMIT 2 disk 30
EMIT 3 net -5
TOP 3 3
TOP 6 3
EMIT 7 net 5
TOP 7 2
TOP 15 2
```
Output:
```
mem:50 cpu:30 disk:30
cpu:30 disk:30 net:-5
net:0
NONE
```

### Constraints
Up to 200,000 commands, up to 20,000 distinct metrics, and `1 <= k <= 20`. `STATS` should maintain windowed min and max in O(1) amortized time (monotonic deques), not by rescanning the window. `TOP` should not scan every metric (maintain a global expiry queue and a lazy max-heap).

---

## Problem 4: Indexed Table Query Engine

Maintain an in-memory typed table and execute filtered, sorted queries. Read commands from stdin, one per line, until EOF; ignore empty lines. All values are non-empty strings without whitespace; columns declared `int` hold base-10 signed integers. Print output only for query commands.

### Part 1
- First non-empty line: `SCHEMA col1:type1 col2:type2 ... colK:typeK` (`1 <= K <= 8`). Column names are distinct; each type is `str` or `int`. The first column (`col1`) is the unique primary key and always has type `str`.
- `INSERT v1 v2 ... vK`: insert a row with values matching the schema columns in order. If a row with primary key `v1` already exists, replace it completely.
- `UPDATE pk col val`: update column `col` of row `pk` to `val` (no-op if `pk` does not exist; `col` is never the primary key).
- `DELETE pk`: delete row `pk` (no-op if missing).
- `FIND col val ORDER sort_col ASC|DESC LIMIT k`: find all rows where `row[col] == val` (compared by column type). Sort matching rows by `sort_col` (`ASC` or `DESC`), breaking ties by primary key ascending (`str` order). Print up to the first `k` (`k >= 1`) primary keys joined by `,`, or `NONE` if no rows match.

Input:
```
SCHEMA id:str dept:str level:int
INSERT u1 eng 3
INSERT u2 eng 5
INSERT u3 ops 5
INSERT u4 eng 5
FIND dept eng ORDER level DESC LIMIT 2
UPDATE u1 level 6
FIND dept eng ORDER level DESC LIMIT 3
DELETE u2
FIND dept eng ORDER level ASC LIMIT 5
FIND dept sales ORDER level ASC LIMIT 5
```
Output:
```
u2,u4
u1,u2,u4
u4,u1
NONE
```

### Part 2: Multi-Predicate Queries
- `FIND_ALL c1=v1 c2=v2 ... ORDER sort_col ASC|DESC LIMIT k`: find all rows satisfying **every** `col=val` equality predicate (`>= 1` predicates; contradictory predicates on the same column match zero rows). Sort and print up to `k` primary keys joined by `,` (or `NONE`), using the same sort and tie-break rules as `FIND`.
- `COUNT_ALL c1=v1 c2=v2 ...`: print the number of rows satisfying every given `col=val` equality predicate.

Input:
```
SCHEMA id:str dept:str status:str score:int
INSERT e1 eng active 90
INSERT e2 eng active 95
INSERT e3 eng inactive 99
INSERT e4 ops active 95
INSERT e5 eng active 95
COUNT_ALL dept=eng status=active
FIND_ALL status=active dept=eng ORDER score DESC LIMIT 2
UPDATE e2 status inactive
COUNT_ALL dept=eng status=active
FIND_ALL dept=eng status=active score=95 ORDER id ASC LIMIT 5
FIND_ALL dept=eng dept=ops ORDER id ASC LIMIT 5
```
Output:
```
3
e2,e5
2
e5
NONE
```

### Constraints
Up to 120,000 commands and 50,000 active rows. Maintain equality indexes per column so `FIND` avoids full-table scans. For `FIND_ALL` and `COUNT_ALL`, intersect starting from the smallest index bucket (most selective predicate first) rather than scanning a large predicate bucket.
