# Topic 32 - Exercise 4: Make the race visible
#
# What to do:
#   1. Run the code below several times. How much is missing?
#   2. Explain with the values of two threads how money gets lost.
#   3. Repair it with a Lock.
#   4. Repair it a second time without a Lock: each thread returns its own sum, and the main thread adds them up.
#   5. Compare the times of the two solutions.
#
# Hints:
#   - with lock: around reading AND writing, not only around writing.
#
# You're done when:
#   - Both versions always give exactly 1000.

import time
from concurrent.futures import ThreadPoolExecutor

budget = {"used": 0}


def spend(amount):
    before = budget["used"]
    time.sleep(0.0001)          # another thread can have its turn here
    budget["used"] = before + amount


with ThreadPoolExecutor(max_workers=10) as pool:
    list(pool.map(spend, [1] * 1000))

print("used:", budget["used"], "expected: 1000")

# Write your code below
