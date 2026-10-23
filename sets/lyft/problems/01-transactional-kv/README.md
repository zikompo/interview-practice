# Problem 1: Transactional Key-Value Store [Reported]

Read commands from stdin, one per line, until EOF. Print output only for commands that produce it.

## Part 1
- `SET key value`: set key to value.
- `GET key`: print the value, or `NULL` if unset.
- `DELETE key`: remove the key (no-op if missing).
- `COUNT value`: print how many keys currently have this value.

Input:
```
SET a 10
SET b 10
COUNT 10
GET a
DELETE a
GET a
COUNT 10
```
Output:
```
2
10
NULL
1
```

## Part 2: Nested transactions
- `BEGIN`: open a new transaction block (blocks can nest).
- `ROLLBACK`: undo everything in the most recent open block and close it. Print `NO TRANSACTION` if none is open.
- `COMMIT`: make all open blocks permanent and close them all. Print `NO TRANSACTION` if none is open.

Input:
```
SET a 10
BEGIN
SET a 20
GET a
BEGIN
DELETE a
GET a
ROLLBACK
GET a
ROLLBACK
GET a
ROLLBACK
```
Output:
```
20
NULL
20
10
NO TRANSACTION
```

Input:
```
BEGIN
SET x 5
BEGIN
SET x 6
COMMIT
GET x
ROLLBACK
```
Output:
```
6
NO TRANSACTION
```

## Constraints
Up to 100,000 commands. `COUNT` should not scan every key. Rollback cost should depend on how many changes the block made, not on total store size.
