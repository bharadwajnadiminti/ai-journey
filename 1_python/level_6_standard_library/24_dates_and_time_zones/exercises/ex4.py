# Topic 24 - Exercise 4: A report per hour
#
# What to do:
#   1. Group the requests by the full hour in India and count them.
#   2. Hours without a request between the first and the last one also appear, with 0.
#   3. Print a bar for each hour: "14:00 ###".
#   4. Print the busiest hour.
#
# Hints:
#   - local.replace(minute=0, second=0, microsecond=0) gives the full hour.
#   - Go from the first to the last hour with a while loop and timedelta(hours=1).
#
# You're done when:
#   - There are 4 lines, and one of them has no bar.

requests = [
    "2026-03-02T08:35:10+00:00",
    "2026-03-02T08:50:00+00:00",
    "2026-03-02T09:29:59+00:00",
    "2026-03-02T09:30:00+00:00",
    "2026-03-02T11:45:00+00:00",
]

# Write your code below
