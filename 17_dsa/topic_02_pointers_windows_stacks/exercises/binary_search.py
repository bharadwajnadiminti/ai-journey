# Topic 2 - Exercise 4: Binary search over the answer
#
# 1. Solve Binary Search, Search in Rotated Sorted Array and Koko Eating Bananas.
# 2. first_true(low, high, check): the smallest value for which check is true. All further parts use it.
# 3. batch_size.py: simulate a GPU: fits(batch, length) is true if weights + batch * length * bytes_per_token stays below 24 GB. Find the largest batch for 6 text lengths. Count the calls of fits.
# 4. first_bad.py: 200 prompt versions, from one unknown version on, the score is worse. Each evaluation costs 2 dollars. Find the version, and print the costs compared with trying all.
# 5. What happens if the evaluation is noisy and is wrong in 10% of cases? Simulate it 1,000 times, and improve it by measuring several times.
#
# Write your code in place of the three dots, and keep the names.

from collections.abc import Callable


def first_true(low: int, high: int, check: Callable[[int], bool]) -> int:
    """The smallest value from low up to, but not including, high for which check is true. high if there's none."""
    ...


def search(numbers: list[int], target: int) -> int:
    """The position of target in the sorted numbers, or -1."""
    ...


def search_rotated(numbers: list[int], target: int) -> int:
    """The same for a sorted list that was cut once and swapped, such as [4, 5, 6, 7, 0, 1, 2]. No number is there twice."""
    ...
