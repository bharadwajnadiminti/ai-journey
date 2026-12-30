# Topic 5 - Exercise 2: Islands and other grids
#
# 1. grid.py: neighbours(r, c, rows, cols) as a generator. All the solutions use it.
# 2. Solve Number of Islands, Max Area of Island, Rotting Oranges, Walls and Gates, Pacific Atlantic Water Flow, Surrounded Regions.
# 3. None of them changes the input. Test it.
# 4. Number of Islands with DFS, BFS and union-find: the same result with 300 random grids.
# 5. A grid of 1,000 x 1,000 that's all land: which version survives it? What happens with recursion?
#
# Write your code in place of the three dots, and keep the names.

from grid import neighbours


def islands_dfs(grid: list[list[int]]) -> int:
    """How many areas of connected land (1) are there? 0 is water. With your own stack."""
    ...


def islands_bfs(grid: list[list[int]]) -> int:
    """The same with a queue."""
    ...


def islands_union(grid: list[list[int]]) -> int:
    """The same with union-find."""
    ...


def max_area(grid: list[list[int]]) -> int:
    """The number of fields of the largest island, 0 if there's no land."""
    ...
