# Problem 2: Weighted Network Routing

Compute minimum-latency paths on an undirected weighted network graph. The first non-empty line contains `N M` (`1 <= N <= 50,000`, `0 <= M <= 150,000`) for nodes `0` through `N - 1`. The next `M` non-empty lines each contain `u v w` (`0 <= u, v < N`, integer latency `1 <= w <= 10^9`), representing an undirected link between `u` and `v` (parallel edges and self-loops may appear). Remaining non-empty lines are routing queries.

## Part 1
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

## Part 2: Express Bypass Passes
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

## Constraints
Up to `N = 50,000`, `M = 150,000`, and 10 queries for `ROUTE`; up to `N = 20,000`, `M = 60,000`, `k <= 8`, and 10 queries for `EXPRESS`. Use heap-based Dijkstra (and layered state-space Dijkstra for `EXPRESS`); O(N^2) shortest paths or Bellman-Ford will time out.
