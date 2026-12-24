# Topic 32 - Exercise 1: How many threads make sense?
#
# What to do:
#   1. Simulate 20 downloads of 0.1 seconds each.
#   2. Measure the time with 1, 5, 20 and 40 threads, and print a small table.
#   3. Explain in a comment why it doesn't get faster with more than 20.
#
# Hints:
#   - ThreadPoolExecutor(max_workers=n) and pool.map
#
# You're done when:
#   - The times are about 2.0, 0.4, 0.1 and 0.1 seconds.

import time


def download(number):
    time.sleep(0.1)
    return number

# Write your code below
