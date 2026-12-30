# Topic 6 - Exercise 3: Intervals for an appointment agent
#
# 1. Solve Merge Intervals, Insert Interval, Non-overlapping Intervals, Meeting Rooms I and II.
# 2. calendar_tools.py: busy(person, day), free_slots(people, day, minutes), book(person, start, end) with a check for overlaps.
# 3. free_slots only offers working hours of 9 to 18 and leaves out the time between 13 and 14.
# 4. Two people in different time zones (zoneinfo). Store everything in UTC, convert only for display.
# 5. Describe the three functions as tools for a model: name, description, JSON schema.
# 6. Tests: touching appointments, an appointment across midnight, no free time, one person completely free.
#
# Write your code in place of the three dots, and keep the names.

def merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Joins intervals that overlap or touch. [(1, 3), (2, 6), (8, 10)] gives [(1, 6), (8, 10)]."""
    ...


def insert(intervals: list[tuple[int, int]], new: tuple[int, int]) -> list[tuple[int, int]]:
    """The intervals are sorted and don't touch. Inserts a new one, and joins where necessary."""
    ...


def fewest_removals(intervals: list[tuple[int, int]]) -> int:
    """How many do you have to remove at least, so that none overlap? Touching is allowed."""
    ...


def can_attend_all(meetings: list[tuple[int, int]]) -> bool:
    """Can one person go to all the meetings? One may begin when another one ends."""
    ...


def rooms_needed(meetings: list[tuple[int, int]]) -> int:
    """How many rooms do they need at the same time?"""
    ...
