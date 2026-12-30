# Topic 3 - Exercise 4: Make recursion quick
#
# 1. Fibonacci, climbing stairs with 1, 2 or 3 steps, and the number of ways in a grid: each simply recursive.
# 2. Count the calls with a counter for n = 10, 15, 20, 25 (grid: 5x5 to 10x10).
# 3. The same with functools.cache. Count again.
# 4. The same with your own decorator remember, which you write yourself. It has to work with several arguments.
# 5. Pow(x, n) in O(log n), also for negative n. Count the multiplications for n = 1,000,000.
# 6. merge_sort for a list, and a test against sorted() with 200 random lists.
# 7. notes.md: draw the call tree for n = 5, and mark what's calculated several times.
#
# Write your code in place of the three dots, and keep the names.

def fib(n: int) -> int:
    """0, 1, 1, 2, 3, 5: fib(0) is 0, and fib(5) is 5."""
    ...


def stairs(n: int) -> int:
    """How many ways are there to climb n stairs with 1, 2 or 3 steps at a time? stairs(4) is 7."""
    ...


def grid_ways(rows: int, columns: int) -> int:
    """How many ways lead from the top left field to the bottom right one, only right and down? grid_ways(3, 3) is 6."""
    ...


def remember(function):
    """Your own decorator: for the same arguments, the function is only calculated once."""
    ...


def power(x: float, n: int) -> float:
    """x to the power of n in O(log n), also for negative n. Without ** and pow."""
    ...


def merge_sort(numbers: list) -> list:
    """A new, sorted list. Without sorted and sort."""
    ...
