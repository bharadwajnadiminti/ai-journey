# Topic 33 - Exercise 1: A cache with a limit
#
# What to do:
#   1. Write a class LimitedCache(max_entries) with get(key) and put(key, value). If it's full, the oldest entry is removed.
#   2. Use tracemalloc to show that the memory stops growing: measure after 1,000, 5,000 and 10,000 entries.
#   3. Compare with a normal dict.
#   4. Change it so that the entry that hasn't been USED for the longest time is removed.
#
# Hints:
#   - dicts keep their order, and next(iter(d)) is the oldest key.
#   - tracemalloc.get_traced_memory()[0] is the current value.
#
# You're done when:
#   - With the limit, the three values are nearly the same, and with the dict they grow.

import tracemalloc


def big_value(n):
    return f"answer number {n} " * 50

# Write your code below
