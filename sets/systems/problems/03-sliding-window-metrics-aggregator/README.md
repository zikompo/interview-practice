# Problem 3: Sliding-Window Metrics Aggregator

Aggregate integer telemetry streams per metric over a sliding time window. The first non-empty line contains a positive integer `W`, the window size. Remaining non-empty lines are commands with non-negative, non-decreasing integer timestamps `t`. Metric names are non-empty strings without whitespace, and values are signed integers. Print output only for query commands.

## Part 1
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

## Part 2: Top-K Active Metrics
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

## Constraints
Up to 200,000 commands, up to 20,000 distinct metrics, and `1 <= k <= 20`. `STATS` should maintain windowed min and max in O(1) amortized time (monotonic deques), not by rescanning the window. `TOP` should not scan every metric (maintain a global expiry queue and a lazy max-heap).
