"""A Hashiwokakero (bridges) puzzle solver - built from scratch -
backtracks over how many bridges (0, 1, or 2) connect each
line-of-sight pair of islands, pruning the moment an island's
bridge count could no longer possibly reach its required number,
and verifying the "no crossings" and "all islands connected" rules
once every connection is decided.

## What counts as a possible connection

Two islands can only be joined by a bridge if they share a row or
column with no other island strictly between them - that's the
entire set of connections worth considering at all, since no real
Hashiwokakero bridge ever skips over another island. Everything
else in the search (how many bridges, 0 to 2, go on each of these
candidate connections) is decided by backtracking.

## Why bridge-count pruning works mid-search

Every island has a required total bridge count. As connections
touching that island get assigned a bridge count one at a time, the
running sum can only increase - so the moment it already exceeds
the island's requirement, that branch can never be fixed by any
later assignment and is abandoned immediately, long before every
connection is decided.

## Why crossings and connectivity are checked only at the end

Two candidate connections cross only if one is horizontal and the
other vertical and their lines of sight intersect at some interior
point - whether a crossing actually happens depends on BOTH
connections ending up with at least one bridge, which isn't known
until the whole assignment is complete. Similarly, "every island
reachable from every other" is a property of the finished bridge
graph as a whole, not something that can be partially verified
along the way - so both rules are checked only once every
connection has a final bridge count.
"""

from __future__ import annotations

__all__ = ["find_connections", "solve"]


def find_connections(islands):
    """`islands` is a dict `{island_id: (row, col, required)}`.
    Returns a list of `(id1, id2)` pairs (ordered so `id1 < id2` in
    `islands`' insertion order is not assumed - callers should treat
    pairs as unordered) for every pair of islands sharing a row or
    column with no other island strictly between them."""
    ids = list(islands)
    connections = []

    for i, id1 in enumerate(ids):
        r1, c1, _ = islands[id1]
        for id2 in ids[i + 1:]:
            r2, c2, _ = islands[id2]

            if r1 == r2:
                lo, hi = sorted((c1, c2))
                blocked = any(
                    islands[other][0] == r1 and lo < islands[other][1] < hi
                    for other in ids if other != id1 and other != id2
                )
                if not blocked:
                    connections.append((id1, id2))
            elif c1 == c2:
                lo, hi = sorted((r1, r2))
                blocked = any(
                    islands[other][1] == c1 and lo < islands[other][0] < hi
                    for other in ids if other != id1 and other != id2
                )
                if not blocked:
                    connections.append((id1, id2))

    return connections


def _segments_cross(islands, pair1, pair2):
    (a1, b1), (a2, b2) = pair1, pair2
    r1a, c1a, _ = islands[a1]
    r1b, c1b, _ = islands[b1]
    r2a, c2a, _ = islands[a2]
    r2b, c2b, _ = islands[b2]

    horizontal1 = r1a == r1b
    horizontal2 = r2a == r2b
    if horizontal1 == horizontal2:
        return False

    if horizontal1:
        h_row, h_lo, h_hi = r1a, *sorted((c1a, c1b))
        v_col, v_lo, v_hi = c2a, *sorted((r2a, r2b))
    else:
        h_row, h_lo, h_hi = r2a, *sorted((c2a, c2b))
        v_col, v_lo, v_hi = c1a, *sorted((r1a, r1b))

    return h_lo < v_col < h_hi and v_lo < h_row < v_hi


def _connected_graph(islands, assignment):
    adjacency = {island_id: set() for island_id in islands}
    for (id1, id2), count in assignment.items():
        if count > 0:
            adjacency[id1].add(id2)
            adjacency[id2].add(id1)

    all_ids = list(islands)
    if not all_ids:
        return True

    visited = {all_ids[0]}
    stack = [all_ids[0]]
    while stack:
        current = stack.pop()
        for neighbor in adjacency[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                stack.append(neighbor)

    return len(visited) == len(all_ids)


def solve(islands):
    """Returns a dict `{(id1, id2): bridge_count}` for every
    candidate connection, or `None` if unsolvable."""
    connections = find_connections(islands)
    assignment = {}

    def running_degree(island_id):
        return sum(
            count for (a, b), count in assignment.items()
            if a == island_id or b == island_id
        )

    def backtrack(index):
        if index == len(connections):
            if any(running_degree(i) != islands[i][2] for i in islands):
                return False
            if not _connected_graph(islands, assignment):
                return False
            return True

        id1, id2 = connections[index]
        for count in (0, 1, 2):
            if count > 0 and any(
                _segments_cross(islands, (id1, id2), other_pair)
                for other_pair, other_count in assignment.items()
                if other_count > 0
            ):
                continue

            assignment[(id1, id2)] = count
            if running_degree(id1) <= islands[id1][2] and running_degree(id2) <= islands[id2][2]:
                if backtrack(index + 1):
                    return True
            del assignment[(id1, id2)]

        return False

    if backtrack(0):
        return dict(assignment)
    return None
