# Topic 5 - Exercise 1: Backtracking with a counter
#
# 1. Solve Subsets, Subsets II, Permutations, Combination Sum, Combination Sum II, Palindrome Partitioning.
# 2. Each with the same skeleton. Mark the three places (choose, continue, take back) with a comment.
# 3. Compare subsets and permutations with itertools (same results, after sorting).
# 4. For Combination Sum: count the calls with and without cutting off early (sorted numbers, break).
# 5. counts.md: table with inputs of 5, 10 and 15 numbers. How much does cutting off save?
#
# Write your code in place of the three dots, and keep the names.

def subsets(numbers: list[int]) -> list[list[int]]:
    """All the selections from different numbers, also the empty one. [1, 2] gives [[], [1], [1, 2], [2]], in any order."""
    ...


def subsets_ii(numbers: list[int]) -> list[list[int]]:
    """The same if numbers may be there several times. No selection may appear twice in the result."""
    ...
