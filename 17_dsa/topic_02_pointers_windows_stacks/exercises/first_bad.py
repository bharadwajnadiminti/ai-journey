# Topic 2 - Exercise 4: Binary search over the answer
#
# Write your code in place of the three dots, and keep the names.

from collections.abc import Callable


def first_bad(versions: int, is_bad: Callable[[int], bool]) -> int:
    """The first bad version from 1 to versions. All the later ones are bad too. Each call of is_bad costs 2 dollars."""
    ...


def first_bad_noisy(versions: int, is_bad: Callable[[int], bool], repeats: int) -> int:
    """The same if is_bad is sometimes wrong: ask `repeats` times for each version and believe the majority."""
    ...
