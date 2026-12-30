# Problem 1: Conference Room Scheduler

Manage room reservations across `R` numbered conference rooms (`1` to `R`). The first non-empty line gives `R` (`1 <= R <= 100,000`). Remaining non-empty lines are timestamped commands in non-decreasing non-negative integer timestamp `t` order. Booking IDs are unique non-empty strings without whitespace, and durations are positive integers (`>= 1`). Print output only for commands and events that produce it.

## Part 1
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

## Part 2: Early Cancellations and Priority Waitlist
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

## Constraints
`1 <= R <= 100,000` and up to `100,000` commands. Avoid linear scans over all `R` rooms or over the waitlist; use min-heaps for free rooms and active end times, and a priority queue with lazy deletion for cancellations.
