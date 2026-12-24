# Topic 24 - Exercise 1: Working hours
#
# What to do:
#   1. The times are in UTC. Count how many of them are between 9:00 (included) and 18:00 (not included) in India.
#   2. Count how many are at a weekend in India.
#   3. Print for each one: UTC, India, and "office hours", "outside" or "weekend".
#
# Hints:
#   - datetime.fromisoformat, astimezone, .hour, .weekday()
#   - weekday() gives 0 for Monday and 5 for Saturday.
#
# You're done when:
#   - 2 are within working hours on a weekday, and 2 are at a weekend.

times = [
    "2026-03-02T03:30:00+00:00",
    "2026-03-02T12:15:00+00:00",
    "2026-03-02T12:45:00+00:00",
    "2026-03-06T18:45:00+00:00",
    "2026-03-07T06:00:00+00:00",
]

# Write your code below
