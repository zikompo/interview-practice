# Problem 3: Hierarchical Route Matcher

Implement an HTTP-style path router with wildcard matching and deterministic precedence. Read commands from stdin, one per line, until EOF; ignore empty lines. A path begins with `/` and has zero or more `/`-separated non-empty segments containing lowercase letters, digits, hyphens, or underscores, with no trailing `/` except for the root path `/`. Handlers are non-empty strings without whitespace.

## Part 1
- `ADD pattern handler`: register `pattern` with `handler`. Each segment in `pattern` is either a literal segment or the single-segment wildcard `*` (matches any single segment). Adding an already-registered exact `pattern` overwrites its `handler`.
- `MATCH path`: print the `handler` of the highest-precedence registered pattern that matches `path`, or `NOT_FOUND` if none matches.
- **Precedence**: compare two matching patterns segment by segment from left to right; at the first segment position where they differ, a literal segment beats `*`.

Input:
```
ADD /users/*/profile user_profile
ADD /users/admin/* admin_any
ADD /users/admin/settings admin_settings
ADD /*/admin/profile star_admin
MATCH /users/admin/settings
MATCH /users/admin/profile
MATCH /users/alice/profile
MATCH /orgs/admin/profile
MATCH /users/admin
```
Output:
```
admin_settings
admin_any
user_profile
star_admin
NOT_FOUND
```

## Part 2: Catch-All Suffixes, Removal, and Precedence Listing
- `ADD pattern handler` may now also end with `**` as its final segment (e.g. `/**`, `/api/**`, `/api/*/**`). A trailing `**` matches **zero or more** trailing path segments (so `/api/**` matches `/api`, `/api/v1`, and `/api/v1/users`; `/**` matches every path including `/`).
- **Extended precedence**: for a path of length `L`, each matching pattern matches segment `i` (`0 <= i < L`) via a literal (rank 3), `*` (rank 2), or `**` (rank 1). Compare matching patterns left to right across `0 .. L - 1`; higher rank wins at the first differing position. If all `L` positions tie (a pattern without `**` vs. one ending in a 0-segment `**`, such as `/api` vs. `/api/**` on `/api`), the exact pattern without `**` wins.
- `REMOVE pattern`: delete the exact registered `pattern` (no-op if not present).
- `MATCH_ALL path`: print the handlers of **all** matching patterns ordered from highest precedence to lowest precedence, joined by `,`, or `NOT_FOUND` if none matches.

Input:
```
ADD /** fallback
ADD /api/** api_catchall
ADD /api api_root
ADD /api/*/items any_items
ADD /api/v1/** v1_catchall
MATCH /api
MATCH_ALL /api
MATCH_ALL /api/v1/items
REMOVE /api/v1/**
MATCH_ALL /api/v1/items
REMOVE /api
MATCH /api
```
Output:
```
api_root
api_root,api_catchall,fallback
v1_catchall,any_items,api_catchall,fallback
any_items,api_catchall,fallback
api_catchall
```

## Constraints
Up to 100,000 commands, up to 50,000 active routes, and path depth up to 12 segments. Index routes in a segment trie (pruning empty nodes on `REMOVE`) rather than scanning every registered route on each `MATCH` or `MATCH_ALL`.
