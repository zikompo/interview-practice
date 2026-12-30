# Problem 4: Indexed Table Query Engine

Maintain an in-memory typed table and execute filtered, sorted queries. Read commands from stdin, one per line, until EOF; ignore empty lines. All values are non-empty strings without whitespace; columns declared `int` hold base-10 signed integers. Print output only for query commands.

## Part 1
- First non-empty line: `SCHEMA col1:type1 col2:type2 ... colK:typeK` (`1 <= K <= 8`). Column names are distinct; each type is `str` or `int`. The first column (`col1`) is the unique primary key and always has type `str`.
- `INSERT v1 v2 ... vK`: insert a row with values matching the schema columns in order. If a row with primary key `v1` already exists, replace it completely.
- `UPDATE pk col val`: update column `col` of row `pk` to `val` (no-op if `pk` does not exist; `col` is never the primary key).
- `DELETE pk`: delete row `pk` (no-op if missing).
- `FIND col val ORDER sort_col ASC|DESC LIMIT k`: find all rows where `row[col] == val` (compared by column type). Sort matching rows by `sort_col` (`ASC` or `DESC`), breaking ties by primary key ascending (`str` order). Print up to the first `k` (`k >= 1`) primary keys joined by `,`, or `NONE` if no rows match.

Input:
```
SCHEMA id:str dept:str level:int
INSERT u1 eng 3
INSERT u2 eng 5
INSERT u3 ops 5
INSERT u4 eng 5
FIND dept eng ORDER level DESC LIMIT 2
UPDATE u1 level 6
FIND dept eng ORDER level DESC LIMIT 3
DELETE u2
FIND dept eng ORDER level ASC LIMIT 5
FIND dept sales ORDER level ASC LIMIT 5
```
Output:
```
u2,u4
u1,u2,u4
u4,u1
NONE
```

## Part 2: Multi-Predicate Queries
- `FIND_ALL c1=v1 c2=v2 ... ORDER sort_col ASC|DESC LIMIT k`: find all rows satisfying **every** `col=val` equality predicate (`>= 1` predicates; contradictory predicates on the same column match zero rows). Sort and print up to `k` primary keys joined by `,` (or `NONE`), using the same sort and tie-break rules as `FIND`.
- `COUNT_ALL c1=v1 c2=v2 ...`: print the number of rows satisfying every given `col=val` equality predicate.

Input:
```
SCHEMA id:str dept:str status:str score:int
INSERT e1 eng active 90
INSERT e2 eng active 95
INSERT e3 eng inactive 99
INSERT e4 ops active 95
INSERT e5 eng active 95
COUNT_ALL dept=eng status=active
FIND_ALL status=active dept=eng ORDER score DESC LIMIT 2
UPDATE e2 status inactive
COUNT_ALL dept=eng status=active
FIND_ALL dept=eng status=active score=95 ORDER id ASC LIMIT 5
FIND_ALL dept=eng dept=ops ORDER id ASC LIMIT 5
```
Output:
```
3
e2,e5
2
e5
NONE
```

## Constraints
Up to 120,000 commands and 50,000 active rows. Maintain equality indexes per column so `FIND` avoids full-table scans. For `FIND_ALL` and `COUNT_ALL`, intersect starting from the smallest index bucket (most selective predicate first) rather than scanning a large predicate bucket.
