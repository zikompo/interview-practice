# Problem 3: Autocomplete [Reported]

## Input format
- Line 1: `N`, the number of dictionary words.
- Line 2: `Q`, the number of queries.
- Next `N` lines: one dictionary word each (lowercase letters).
- Next `Q` lines: one prefix each.

## Part 1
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

## Part 2: Rank by frequency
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

## Constraints
Up to 100,000 words and 100,000 queries. Don't scan the whole dictionary per query.
