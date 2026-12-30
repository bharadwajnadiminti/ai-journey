# Topic 6 - Exercise 3: Intervals for an appointment agent
#
# Write your code in place of the three dots, and keep the names.

from datetime import date, datetime
from zoneinfo import ZoneInfo

ZONES = {"asha": ZoneInfo("Asia/Kolkata"), "ben": ZoneInfo("Europe/London")}     # add more people if you like


def book(person: str, start: datetime, end: datetime) -> bool:
    """Books an appointment. False if it overlaps with another one of this person. ValueError without a time zone, or if end isn't after start."""
    ...


def busy(person: str, day: date) -> list[tuple[datetime, datetime]]:
    """The appointments that touch this day in the person's own time zone, sorted, in UTC."""
    ...


def free_slots(people: list[str], day: date, minutes: int) -> list[tuple[datetime, datetime]]:
    """The gaps, in UTC, in which all of them are free for at least this long.

    Each person works from 9 to 13 and from 14 to 18 on this day, in their own time zone.
    """
    ...
