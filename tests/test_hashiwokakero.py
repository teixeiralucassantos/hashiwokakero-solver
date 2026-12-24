from hashiwokakero_solver import find_connections, solve


def _validate(islands, assignment):
    if assignment is None:
        return False
    degree = {i: 0 for i in islands}
    for (a, b), count in assignment.items():
        if count not in (0, 1, 2):
            return False
        degree[a] += count
        degree[b] += count
    for island_id, (_r, _c, required) in islands.items():
        if degree[island_id] != required:
            return False

    adjacency = {i: set() for i in islands}
    for (a, b), count in assignment.items():
        if count > 0:
            adjacency[a].add(b)
            adjacency[b].add(a)
    ids = list(islands)
    visited = {ids[0]}
    stack = [ids[0]]
    while stack:
        current = stack.pop()
        for neighbor in adjacency[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                stack.append(neighbor)
    return len(visited) == len(ids)


class TestFindConnections:
    def test_a_middle_island_blocks_the_direct_connection_behind_it(self):
        islands = {"A": (0, 0, 1), "B": (0, 2, 2), "C": (0, 4, 1)}
        connections = find_connections(islands)
        assert ("A", "C") not in connections and ("C", "A") not in connections
        assert ("A", "B") in connections
        assert ("B", "C") in connections


class TestBasicSolving:
    def test_two_islands_each_needing_one_bridge_use_exactly_one(self):
        islands = {"A": (0, 0, 1), "B": (0, 2, 1)}
        result = solve(islands)
        assert _validate(islands, result)
        assert result[("A", "B")] == 1

    def test_two_islands_each_needing_two_bridges_use_exactly_two(self):
        islands = {"A": (0, 0, 2), "B": (0, 2, 2)}
        result = solve(islands)
        assert _validate(islands, result)
        assert result[("A", "B")] == 2

    def test_a_four_island_square_is_solved(self):
        islands = {
            "A": (0, 0, 2), "B": (0, 2, 2),
            "C": (2, 0, 2), "D": (2, 2, 2),
        }
        result = solve(islands)
        assert _validate(islands, result)


class TestUnsolvablePuzzles:
    def test_two_disconnected_island_pairs_are_unsolvable(self):
        """No candidate connection exists between the two pairs at
        all (they're far apart with no shared row/column), so no
        bridge assignment can ever make the graph connected."""
        islands = {
            "A": (0, 0, 1), "B": (0, 2, 1),
            "C": (10, 10, 1), "D": (10, 12, 1),
        }
        assert solve(islands) is None


class TestAssignmentValidity:
    def test_every_solution_satisfies_degree_and_connectivity(self):
        islands = {
            "A": (0, 0, 2), "B": (0, 2, 2),
            "C": (2, 0, 2), "D": (2, 2, 2),
        }
        result = solve(islands)
        assert _validate(islands, result)
