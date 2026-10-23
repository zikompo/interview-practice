# Problem 5: Driver Earnings Report [Style]

## Part 1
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

## Part 2: Cancellations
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

## Note
Floating point will bite you on the rounding. Look up Python's `decimal` module.
