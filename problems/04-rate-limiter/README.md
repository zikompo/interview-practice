# Problem 4: Rate Limiter [Style]

## Part 1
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

## Part 2: Per-user overrides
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

## Constraints
Up to 200,000 lines. Old timestamps should be dropped efficiently.
