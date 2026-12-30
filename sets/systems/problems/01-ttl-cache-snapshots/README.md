# Problem 1: TTL Cache with Snapshots

Build an in-memory key-value cache with per-key expiration times and point-in-time snapshots. Read commands from stdin, one per line, until EOF. Ignore empty lines. Timestamps `t` are non-negative integers and are non-decreasing across the input. Keys, values, and snapshot names are non-empty strings without whitespace. Print output only for commands that produce it.

## Part 1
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

## Part 2: Point-in-Time Snapshots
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

## Constraints
Up to 150,000 commands and 50,000 distinct keys. `COUNT` should not scan every key (use lazy expiration with a min-heap). `SNAPSHOT` should not copy the entire store; aim for O(1) amortized snapshots and O(log N) `GET_SNAP`.
