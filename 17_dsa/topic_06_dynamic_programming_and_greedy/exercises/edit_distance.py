# Topic 6 - Exercise 2: Edit distance for speech recognition
#
# 1. Solve Longest Common Subsequence, Unique Paths and Edit Distance.
# 2. Fill in the table for "cat" and "cart" by hand first. Then let your code print it.
# 3. operations(a, b): the list of changes, for example [("keep", "c"), ("insert", "r")...]. Applied to a, it has to give b.
# 4. wer.py: word error rate with separate numbers for replaced, missing and additional words, over 10 pairs of sentences that you write yourself.
# 5. spelling.py: for a wrongly typed product name, the 3 nearest from 5,000 names. Stop early as soon as a distance can no longer get below the current third best.
# 6. Measure what stopping early saves.
#
# Write your code in place of the three dots, and keep the names.

def longest_common(first: str, second: str) -> int:
    """The length of the longest common subsequence. "abcde" and "ace" give 3."""
    ...


def unique_paths(rows: int, columns: int) -> int:
    """How many ways lead from the top left field to the bottom right one, only right and down? 3 and 7 give 28."""
    ...


def edit_distance(first: str, second: str) -> int:
    """How many letters do you have to insert, delete or replace at least? "cat" and "cart" give 1."""
    ...


def operations(first: str, second: str) -> list[tuple]:
    """The changes from left to right, as few as possible.

    ("keep", "c"), ("insert", "r"), ("delete", "x") or ("replace", "a", "b"), where "b" is the new letter.
    """
    ...
