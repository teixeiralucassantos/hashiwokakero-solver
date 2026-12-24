# hashiwokakero-solver

A Hashiwokakero (bridges) puzzle solver - built entirely from
scratch - backtracks over how many bridges (0, 1, or 2) connect
each line-of-sight pair of islands, pruning the moment an island's
bridge count could no longer possibly reach its required number.

## Decisions worth knowing

- **What counts as a possible connection**: two islands can only be
  joined if they share a row or column with no other island
  strictly between them - that's the entire candidate set; no real
  bridge ever skips over another island.
- **Bridge-count pruning mid-search**: an island's running bridge
  total only ever increases as connections get assigned, so the
  moment it already exceeds the island's requirement, that branch
  is abandoned immediately rather than waiting for every connection
  to be decided.
- **Crossings and connectivity checked only at the end**: whether
  two connections actually cross, and whether every island is
  reachable from every other, are both properties of the *complete*
  bridge graph - neither can be meaningfully checked from a partial
  assignment, so both are verified only once every connection has a
  final bridge count.

## Usage

```python
from hashiwokakero_solver import solve

islands = {"A": (0, 0, 1), "B": (0, 2, 1)}
solve(islands)   # {("A", "B"): 1}, or None
```

## Tests

`pytest` (6 tests, including a line-of-sight blocking check and a
disconnected-pairs unsolvable case) plus an end-to-end demo: a
5-island plus-shaped layout with an explicit no-crossing check on
the final solution.

- `test_every_solution_satisfies_degree_and_connectivity` is the
  strongest available correctness check - confirming every island's
  bridge count matches its requirement exactly and that the whole
  bridge graph is a single connected component.

## Known limitations

- Plain backtracking over every candidate connection, with no
  smarter variable ordering (such as trying islands with the fewest
  remaining options first) - fine for the island counts this
  project targets, but a puzzle with many islands and many tied
  candidate connections could be slow to solve.
- Does not detect or report when multiple distinct valid bridge
  assignments exist - it returns the first one backtracking finds,
  same as most of this puzzle's hand-designed layouts have anyway
  (well-formed Hashiwokakero puzzles are meant to have exactly one
  solution).
