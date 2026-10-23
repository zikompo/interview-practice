# Problem 2: Globally Versioned Key-Value Store [Reported]

There is one global version counter, starting at 0. Every write increments it.

## Part 1
- `PUT key value`: increment the global version, store the value at that version, print the new version number.
- `GET key`: print the latest value, or `NULL`.
- `GET key version`: print the key's value as of that global version (the latest write to this key at or before that version), or `NULL`.

Input:
```
PUT a apple
PUT b banana
PUT a avocado
GET a
GET a 1
GET a 2
GET b 1
GET c
```
Output:
```
1
2
3
avocado
apple
apple
NULL
NULL
```

## Part 2: Deletes
- `DELETE key`: increment the global version, mark the key as deleted at that version, print the new version. Deleting a missing key still creates a version.

Input:
```
PUT a avocado
DELETE a
GET a
GET a 1
```
Output:
```
1
2
NULL
avocado
```

## Constraints
Up to 200,000 commands. Historical `GET` should be faster than scanning the key's full history.
