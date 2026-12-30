# Algorithms & Problem Solving Practice

## Format

- 90 minutes, Python (stdlib only; common imports are preloaded).
- Read input from **stdin**, write output to **stdout**. Never hardcode file paths.
- Grading: Correctness 45%, Clean Code 35%, Performance 20%.
- Work order: get Part 1 passing, keep your code modular, then extend to Part 2 without breaking Part 1.

---

## Problem 1: Conference Room Scheduler

Manage room reservations across `R` numbered conference rooms (`1` to `R`). The first non-empty line gives `R` (`1 <= R <= 100,000`). Remaining non-empty lines are timestamped commands in non-decreasing non-negative integer timestamp `t` order. Booking IDs are unique non-empty strings without whitespace, and durations are positive integers (`>= 1`). Print output only for commands and events that produce it.

### Part 1
- Every active booking occupies a room for the half-open interval `[start, start + duration)`. Before processing any command at timestamp `t`, all active bookings with `end <= t` finish and release their rooms.
- `BOOK t id duration`: assign the lowest-numbered free room to `id` for `[t, t + duration)` and print `BOOKED id room`. If all `R` rooms are occupied at `t`, print `REJECTED id`.
- `FREE t`: print the number of free rooms at timestamp `t`.

Input:
```
2
BOOK 0 m1 10
BOOK 2 m2 5
BOOK 4 m3 3
FREE 4
BOOK 7 m4 4
FREE 10
BOOK 10 m5 2
```
Output:
```
BOOKED m1 1
BOOKED m2 2
REJECTED m3
0
BOOKED m4 2
1
BOOKED m5 1
```

### Part 2: Early Cancellations and Priority Waitlist
- `WAITBOOK t id duration priority`: after advancing time to `t`, if a room is free, immediately assign the lowest-numbered free room for `[t, t + duration)` and print `ASSIGNED id room t`. Otherwise add `(id, duration, priority)` to the waitlist and print `QUEUED id`. Higher integer `priority` is served first; ties break by earliest `WAITBOOK` arrival order.
- While advancing time to a command's timestamp `t`, process active bookings finishing at `e <= t` in chronological order of `e`. At each finishing instant `e`, release all bookings ending at `e`, then immediately assign free rooms (in ascending room-number order) to the highest-priority waitlisted requests for `[e, e + duration)`, printing `ASSIGNED id room e` for each promotion. Promoted bookings may themselves finish at or before `t` and trigger further promotions.
- `CANCEL t id`: after advancing time to `t` (so bookings ending at `<= t` have already ended naturally), if `id` is currently occupying a room (`end > t`), end it immediately at `t`, print `CANCELLED id`, free its room, and if the waitlist is non-empty immediately promote the top waitlisted request into that room for `[t, t + duration)` and print `ASSIGNED wid room t`. If `id` is on the waitlist, remove it and print `CANCELLED id`. Otherwise print `NOT_FOUND id`.

Input:
```
1
BOOK 0 m1 10
WAITBOOK 1 w1 4 5
WAITBOOK 2 w2 3 10
WAITBOOK 3 w3 5 10
CANCEL 4 m1
FREE 8
CANCEL 9 w1
```
Output:
```
BOOKED m1 1
QUEUED w1
QUEUED w2
QUEUED w3
CANCELLED m1
ASSIGNED w2 1 4
ASSIGNED w3 1 7
0
CANCELLED w1
```

### Constraints
`1 <= R <= 100,000` and up to `100,000` commands. Avoid linear scans over all `R` rooms or over the waitlist; use min-heaps for free rooms and active end times, and a priority queue with lazy deletion for cancellations.

---

## Problem 2: Weighted Network Routing

Compute minimum-latency paths on an undirected weighted network graph. The first non-empty line contains `N M` (`1 <= N <= 50,000`, `0 <= M <= 150,000`) for nodes `0` through `N - 1`. The next `M` non-empty lines each contain `u v w` (`0 <= u, v < N`, integer latency `1 <= w <= 10^9`), representing an undirected link between `u` and `v` (parallel edges and self-loops may appear). Remaining non-empty lines are routing queries.

### Part 1
- `ROUTE src dst`: find the minimum total latency from `src` to `dst`. Among paths with the same minimum latency, choose the one with the fewest hops (edges). Print `<latency> <hops>`, or `-1` if `dst` is unreachable from `src`. If `src == dst`, print `0 0`.

Input:
```
5 6
0 1 4
1 2 4
0 2 8
2 3 3
1 4 10
4 3 1
ROUTE 0 2
ROUTE 0 3
ROUTE 3 3
```
Output:
```
8 1
11 2
0 0
```

### Part 2: Express Bypass Passes
- `EXPRESS src dst k`: find the minimum total latency from `src` to `dst` when you may use at most `k` (`0 <= k <= 8`) express passes. Each express pass reduces the latency of one edge traversal along the path to `0`. Break ties on equal minimum latency by fewest total hops (counting both normal and bypassed edges). Print `<latency> <hops>`, or `-1` if `dst` is unreachable.

Input:
```
5 6
0 1 4
1 2 4
0 2 8
2 3 3
1 4 10
4 3 1
EXPRESS 0 3 0
EXPRESS 0 3 1
EXPRESS 0 3 2
EXPRESS 0 3 5
```
Output:
```
11 2
3 2
0 2
0 2
```

### Constraints
Up to `N = 50,000`, `M = 150,000`, and 10 queries for `ROUTE`; up to `N = 20,000`, `M = 60,000`, `k <= 8`, and 10 queries for `EXPRESS`. Use heap-based Dijkstra (and layered state-space Dijkstra for `EXPRESS`); O(N^2) shortest paths or Bellman-Ford will time out.

---

## Problem 3: Hierarchical Route Matcher

Implement an HTTP-style path router with wildcard matching and deterministic precedence. Read commands from stdin, one per line, until EOF; ignore empty lines. A path begins with `/` and has zero or more `/`-separated non-empty segments containing lowercase letters, digits, hyphens, or underscores, with no trailing `/` except for the root path `/`. Handlers are non-empty strings without whitespace.

### Part 1
- `ADD pattern handler`: register `pattern` with `handler`. Each segment in `pattern` is either a literal segment or the single-segment wildcard `*` (matches any single segment). Adding an already-registered exact `pattern` overwrites its `handler`.
- `MATCH path`: print the `handler` of the highest-precedence registered pattern that matches `path`, or `NOT_FOUND` if none matches.
- **Precedence**: compare two matching patterns segment by segment from left to right; at the first segment position where they differ, a literal segment beats `*`.

Input:
```
ADD /users/*/profile user_profile
ADD /users/admin/* admin_any
ADD /users/admin/settings admin_settings
ADD /*/admin/profile star_admin
MATCH /users/admin/settings
MATCH /users/admin/profile
MATCH /users/alice/profile
MATCH /orgs/admin/profile
MATCH /users/admin
```
Output:
```
admin_settings
admin_any
user_profile
star_admin
NOT_FOUND
```

### Part 2: Catch-All Suffixes, Removal, and Precedence Listing
- `ADD pattern handler` may now also end with `**` as its final segment (e.g. `/**`, `/api/**`, `/api/*/**`). A trailing `**` matches **zero or more** trailing path segments (so `/api/**` matches `/api`, `/api/v1`, and `/api/v1/users`; `/**` matches every path including `/`).
- **Extended precedence**: for a path of length `L`, each matching pattern matches segment `i` (`0 <= i < L`) via a literal (rank 3), `*` (rank 2), or `**` (rank 1). Compare matching patterns left to right across `0 .. L - 1`; higher rank wins at the first differing position. If all `L` positions tie (a pattern without `**` vs. one ending in a 0-segment `**`, such as `/api` vs. `/api/**` on `/api`), the exact pattern without `**` wins.
- `REMOVE pattern`: delete the exact registered `pattern` (no-op if not present).
- `MATCH_ALL path`: print the handlers of **all** matching patterns ordered from highest precedence to lowest precedence, joined by `,`, or `NOT_FOUND` if none matches.

Input:
```
ADD /** fallback
ADD /api/** api_catchall
ADD /api api_root
ADD /api/*/items any_items
ADD /api/v1/** v1_catchall
MATCH /api
MATCH_ALL /api
MATCH_ALL /api/v1/items
REMOVE /api/v1/**
MATCH_ALL /api/v1/items
REMOVE /api
MATCH /api
```
Output:
```
api_root
api_root,api_catchall,fallback
v1_catchall,any_items,api_catchall,fallback
any_items,api_catchall,fallback
api_catchall
```

### Constraints
Up to 100,000 commands, up to 50,000 active routes, and path depth up to 12 segments. Index routes in a segment trie (pruning empty nodes on `REMOVE`) rather than scanning every registered route on each `MATCH` or `MATCH_ALL`.
