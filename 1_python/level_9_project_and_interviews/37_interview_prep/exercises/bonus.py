# Topic 37 - Bonus: Count valid lines
#
# What to do:
#   1. Return the number of valid and broken lines of a JSONL file, without loading it completely.
#   2. Empty lines count as neither.
#   3. Extend it: also return the numbers of the first 5 broken lines.
#   4. Write a test that creates a file with 100,000 lines, and show with tracemalloc that the memory needed stays small.
#
# Hints:
#   - for line in file reads one line at a time.
#   - enumerate(file, start=1) gives you the line numbers.
#
# You're done when:
#   - The memory needed stays below 1 MB.

def count_lines(path):
    """Return (valid, broken)."""
    ...

# Write your code below
