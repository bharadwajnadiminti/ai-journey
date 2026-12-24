# Topic 6 - Bonus: From the raw log to a report per hour
#
# What to do:
#   1. Write ONE pattern with named groups for time, level, model and seconds. The seconds are missing in some lines.
#   2. Collect the lines that don't fit in a list, and print them.
#   3. Convert each time from UTC to India, and count the requests per full hour with a Counter.
#   4. Print one line per hour with a bar, for example "14:00 ###". Hours without a request between the first and the last one also appear, without a bar.
#   5. Collect the seconds per model in a defaultdict(list), and print the average for each model.
#   6. Print the busiest hour.
#
# Hints:
#   - An optional part: (?: took (?P<seconds>[\d.]+)s)?
#   - datetime.fromisoformat understands the Z at the end since Python 3.11.
#   - local.replace(minute=0, second=0, microsecond=0) gives the full hour. Go from the first to the last one with timedelta(hours=1).
#
# You're done when:
#   - 5 lines are read and 1 doesn't fit.
#   - There are 4 hours, from 14:00 to 17:00, and one of them has no bar. The busiest one is 14:00 with 3 requests.
#   - The average is 1.0 s for small and 2.5 s for large.

lines = [
    "2026-03-02T08:35:10Z INFO model=small took 0.8s",
    "2026-03-02T08:50:00Z INFO model=large took 2.5s",
    "2026-03-02T09:29:59Z INFO model=small took 1.2s",
    "--- restart ---",
    "2026-03-02T09:30:00Z ERROR model=large",
    "2026-03-02T11:45:00Z INFO model=small took 1.0s",
]

# Write your code below
