# Topic 19 - Exercise 3: A cache that expires
#
# What to do:
#   1. Write a decorator with a setting: cache_for(seconds).
#   2. For the same arguments, the stored result is returned until it's older than `seconds`.
#   3. The wrapper gets the method clear(), which empties the cache.
#   4. Show with a counter that the function runs again after the time is over.
#
# Hints:
#   - Store (time, result) for each key. The key can be (args, tuple(sorted(kwargs.items()))).
#   - time.monotonic() is the right clock for this.
#   - A function can have attributes: wrapper.clear = ...
#
# You're done when:
#   - Three calls with a pause of 0.15 s before the last one, and cache_for(0.1): the function runs twice.

import time

# Write your code below
