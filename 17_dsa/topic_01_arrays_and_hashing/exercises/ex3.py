# Topic 1 - Exercise 3: Prefix sums for a cost report
#
# 1. Create 1,000,000 numbers: tokens per minute (random, fixed seed).
# 2. class UsageReport with: total(start, end) in O(1) after preparation in O(n), end not included.
# 3. busiest_window(minutes): start and sum of the window with the most tokens.
# 4. count_periods(target): how many continuous periods have exactly this sum? In O(n), with a dictionary.
# 5. Compare each method with a simple version (sum of a slice, nested loops) on small data: the same results for 200 random inputs.
# 6. Measure total() against the simple version on 1,000 random periods.
#
# Write your code in place of the three dots, and keep the names.

class UsageReport:
    """Answers questions about the token usage per minute."""

    def __init__(self, tokens: list[int]):
        ...

    def total(self, start: int, end: int) -> int:
        """The sum from minute start up to, but not including, minute end."""
        ...

    def busiest_window(self, minutes: int) -> tuple[int, int]:
        """(start, sum) of the window of this length with the most tokens. If several are equal, the earliest."""
        ...

    def count_periods(self, target: int) -> int:
        """How many continuous periods of at least one minute have exactly this sum?"""
        ...
