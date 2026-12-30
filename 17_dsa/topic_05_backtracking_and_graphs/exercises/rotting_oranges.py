# Topic 5 - Exercise 2: Islands and other grids
#
# Write your code in place of the three dots, and keep the names.

from grid import neighbours


def minutes_until_rotten(grid: list[list[int]]) -> int:
    """0 is empty, 1 a fresh orange, 2 a rotten one. Each minute, rotten ones infect their neighbours.

    After how many minutes is none fresh any more? -1 if some always stay fresh.
    """
    ...


def walls_and_gates(rooms: list[list[int | None]]) -> list[list[int | None]]:
    """-1 is a wall, 0 a gate, None a room. A new grid in which each room has its distance to the nearest gate.

    A room from which you can't reach any gate stays None.
    """
    ...
