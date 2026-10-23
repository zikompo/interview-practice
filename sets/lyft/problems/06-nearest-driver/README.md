# Problem 6: Nearest Driver on a Grid [Style]

## Part 1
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

## Part 2: Assignment
Each driver can take only one rider. Process riders in reading order; each takes the nearest unassigned reachable driver (ties go to the driver earlier in reading order). Print `rider_row rider_col driver_row driver_col distance`, or `rider_row rider_col NONE`.

Same input as above. Output:
```
0 4 NONE
1 2 2 3 2
2 0 0 0 6
```

## Constraints
Grid up to 500 x 500. For Part 1, one BFS total beats one BFS per rider.
