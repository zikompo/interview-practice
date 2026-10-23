# Lyft Laptop Interview Practice

## Format (from Lyft's prep PDF)

- 90 minutes, your own IDE, internet allowed, any language (use Python).
- Read input from **stdin**, write output to **stdout**. Never hardcode a file path.
- Grading: Correctness 45%, Clean Code 35%, Performance 20%.
- Work order: get Part 1 passing, refactor for clarity, then extend, then optimize.
- If you copy anything from the internet, cite it in a comment.
- Problems are multi-part. Candidates report running out of time on Part 2, so design Part 1 so new commands mean adding a method, not rewriting.

Source tags: **[Reported]** = based on problems candidates say they got in Lyft's laptop round. **[Style]** = written in the same style for extra practice.

---

## Problem 1: Transactional Key-Value Store [Reported]

Read commands from stdin, one per line, until EOF. Print output only for commands that produce it.

### Part 1
- `SET key value`: set key to value.
- `GET key`: print the value, or `NULL` if unset.
- `DELETE key`: remove the key (no-op if missing).
- `COUNT value`: print how many keys currently have this value.

Input:
```
SET a 10
SET b 10
COUNT 10
GET a
DELETE a
GET a
COUNT 10
```
Output:
```
2
10
NULL
1
```

### Part 2: Nested transactions
- `BEGIN`: open a new transaction block (blocks can nest).
- `ROLLBACK`: undo everything in the most recent open block and close it. Print `NO TRANSACTION` if none is open.
- `COMMIT`: make all open blocks permanent and close them all. Print `NO TRANSACTION` if none is open.

Input:
```
SET a 10
BEGIN
SET a 20
GET a
BEGIN
DELETE a
GET a
ROLLBACK
GET a
ROLLBACK
GET a
ROLLBACK
```
Output:
```
20
NULL
20
10
NO TRANSACTION
```

Input:
```
BEGIN
SET x 5
BEGIN
SET x 6
COMMIT
GET x
ROLLBACK
```
Output:
```
6
NO TRANSACTION
```

### Constraints
Up to 100,000 commands. `COUNT` should not scan every key. Rollback cost should depend on how many changes the block made, not on total store size.

---

## Problem 2: Globally Versioned Key-Value Store [Reported]

There is one global version counter, starting at 0. Every write increments it.

### Part 1
- `PUT key value`: increment the global version, store the value at that version, print the new version number.
- `GET key`: print the latest value, or `NULL`.
- `GET key version`: print the key's value as of that global version (the latest write to this key at or before that version), or `NULL`.

Input:
```
PUT a apple
PUT b banana
PUT a avocado
GET a
GET a 1
GET a 2
GET b 1
GET c
```
Output:
```
1
2
3
avocado
apple
apple
NULL
NULL
```

### Part 2: Deletes
- `DELETE key`: increment the global version, mark the key as deleted at that version, print the new version. Deleting a missing key still creates a version.

Input:
```
PUT a avocado
DELETE a
GET a
GET a 1
```
Output:
```
1
2
NULL
avocado
```

### Constraints
Up to 200,000 commands. Historical `GET` should be faster than scanning the key's full history.

---

## Problem 3: Autocomplete [Reported]

### Input format
- Line 1: `N`, the number of dictionary words.
- Line 2: `Q`, the number of queries.
- Next `N` lines: one dictionary word each (lowercase letters).
- Next `Q` lines: one prefix each.

### Part 1
For each prefix, print up to 3 dictionary words starting with it, in lexicographic order, comma-separated (no spaces). If none match, print `-`. Ignore duplicate words.

Input:
```
6
3
car
cart
care
cat
dog
carbon
car
do
z
```
Output:
```
car,carbon,care
dog
-
```

### Part 2: Rank by frequency
Duplicate words now count as frequency. Rank matches by frequency (highest first), breaking ties lexicographically. Still print at most 3.

Input:
```
7
2
cart
car
cart
care
cart
care
dog
ca
d
```
Output:
```
cart,care,car
dog
```

### Constraints
Up to 100,000 words and 100,000 queries. Don't scan the whole dictionary per query.

---

## Problem 4: Rate Limiter [Style]

### Part 1
- Line 1: `L W`. Each user may have at most `L` allowed requests in any window of `W` seconds.
- Remaining lines: `timestamp user_id`, timestamps non-decreasing.
- For each request print `ALLOW` or `DENY`. A request at time `t` is allowed if that user has fewer than `L` allowed requests with timestamp in `(t - W, t]`. Denied requests do not count.

Input:
```
2 10
1 alice
2 alice
3 alice
3 bob
11 alice
12 alice
13 alice
```
Output:
```
ALLOW
ALLOW
DENY
ALLOW
ALLOW
ALLOW
DENY
```

### Part 2: Per-user overrides
Lines of the form `OVERRIDE user_id L` can appear anywhere. They set that user's limit for all later requests and print nothing.

Input:
```
2 10
OVERRIDE vip 3
1 vip
2 vip
3 vip
4 vip
4 alice
```
Output:
```
ALLOW
ALLOW
ALLOW
DENY
ALLOW
```

### Constraints
Up to 200,000 lines. Old timestamps should be dropped efficiently.

---

## Problem 5: Driver Earnings Report [Style]

### Part 1
- Line 1: `BASE PER_KM PER_MIN`, integers in cents.
- Remaining lines: `trip_id driver_id distance_km duration_min surge`. Distance and duration are integers; surge is a decimal like `1.25`.
- Fare = `(BASE + PER_KM * distance + PER_MIN * duration) * surge`, rounded to the nearest cent, half rounding up.
- Print each driver's total earnings in dollars with 2 decimals, sorted by earnings descending, then driver_id ascending. Format: `driver_id amount`.

Input:
```
250 100 30
T1 d1 10 20 1.0
T2 d2 5 10 1.5
T3 d1 2 5 2.0
T4 d3 8 12 1.25
```
Output:
```
d1 30.50
d3 17.63
d2 15.75
```

### Part 2: Cancellations
Lines `CANCEL trip_id` can appear after the trip they cancel. A cancelled trip pays only `BASE` (no surge). Cancelling an unknown trip is ignored.

Input:
```
250 100 30
T1 d1 10 20 1.0
T2 d2 5 10 1.5
T3 d1 2 5 2.0
T4 d3 8 12 1.25
CANCEL T2
```
Output:
```
d1 30.50
d3 17.63
d2 2.50
```

### Note
Floating point will bite you on the rounding. Look up Python's `decimal` module.

---

## Problem 6: Nearest Driver on a Grid [Style]

### Part 1
- Line 1: `R C`.
- Next `R` lines: the grid. `.` road, `#` blocked, `D` available driver, `R` rider. Riders and drivers are passable cells.
- Movement is up, down, left, right, one step per move.
- For each rider in reading order (top to bottom, left to right), print the steps to the nearest driver, or `-1` if unreachable.

Input:
```
3 5
D..#R
##R##
R..D.
```
Output:
```
-1
2
3
```

### Part 2: Assignment
Each driver can take only one rider. Process riders in reading order; each takes the nearest unassigned reachable driver (ties go to the driver earlier in reading order). Print `rider_row rider_col driver_row driver_col distance`, or `rider_row rider_col NONE`.

Same input as above. Output:
```
0 4 NONE
1 2 2 3 2
2 0 0 0 6
```

### Constraints
Grid up to 500 x 500. For Part 1, one BFS total beats one BFS per rider.

---

## Environment spec (for Claude Code)

Build this in the current folder:

```
lyft-practice/
  CLAUDE.md
  run.py
  timer.py
  problems/
    01-transactional-kv/
      README.md          # problem statement, copied from above
      solution.py        # stub only (see template below)
      tests/part1/*.in, *.out
      tests/part2/*.in, *.out
    02-versioned-kv/ ... (same layout for all six problems)
  .reference/            # hidden reference solutions, gitignored
  .hidden-tests/         # hidden tests per problem/part, gitignored
```

### Visible tests
Turn every example above into a test case (`01.in` / `01.out`) under the matching part.

### Hidden tests
Write a reference solution for each problem in `.reference/`, verify it passes every visible example, then use it to generate about 8 hidden tests per part: edge cases (empty input, missing keys, nested rollbacks, ties, unreachable cells, rounding at exactly half a cent) plus one large performance test at the stated constraint size. Never show me reference code or hidden test contents unless I ask.

### Stub template for every `solution.py`
```python
import sys


def main():
    lines = sys.stdin.read().splitlines()
    # TODO


if __name__ == "__main__":
    main()
```

### `run.py`
- `python run.py 1` runs problem 1 against all visible tests.
- `python run.py 1 --part 2` runs only Part 2.
- `python run.py 1 --hidden` also runs hidden tests, showing only PASS/FAIL and the test name, not the input.
- Feeds each `.in` file through stdin, compares stdout to `.out` (ignore trailing whitespace), prints PASS/FAIL, a short diff on failure, and runtime. Flag any test over 2 seconds as SLOW.

### `timer.py`
`python timer.py` starts a 90-minute countdown in the terminal with warnings at 45, 15, and 5 minutes left.

### `CLAUDE.md` (standing rules for future sessions)
- Never write or edit my `solution.py` files unless I explicitly ask.
- No hints unless I say "hint", and then give the smallest useful nudge.
- When I say "review N", grade my problem N solution with Lyft's rubric: Correctness 45% (run visible and hidden tests), Clean Code 35% (structure, naming, functions/classes, comments), Performance 20% (complexity vs. constraints). Give a score out of 100 and the top 3 fixes, without rewriting my code.
- When I say "reset N", restore problem N's stub.
