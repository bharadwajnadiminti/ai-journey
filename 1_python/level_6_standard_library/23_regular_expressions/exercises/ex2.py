# Topic 23 - Exercise 2: Read the logs
#
# What to do:
#   1. Write ONE pattern with named groups for time, level, model and seconds.
#   2. Turn every line that fits into a dict. seconds is a float, or None if it's missing.
#   3. Collect the lines that don't fit in a list, and print them.
#   4. Print the average time per model.
#
# Hints:
#   - An optional part: (?: took (?P<seconds>[\d.]+)s)?
#   - Use fullmatch, so that you notice if something is left over.
#
# You're done when:
#   - 3 lines are read, 1 line doesn't fit, and small has an average of 1.0 s.

lines = [
    "14:05:09 INFO model=small took 0.8s",
    "14:05:12 ERROR model=large",
    "--- restart ---",
    "14:06:01 INFO model=small took 1.2s",
]

# Write your code below
