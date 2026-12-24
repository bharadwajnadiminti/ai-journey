# Topic 30 - Exercise 3: Halve it
#
# What to do:
#   1. broken_step is one of 1,000 steps that damages the data: after it, the checksum is wrong. You may only call state_after(n) to look at the state.
#   2. Find the first bad step with as few calls as possible.
#   3. Write it as a general function first_bad(low, high, is_bad).
#   4. Compare the number of calls with a search from the beginning.
#   5. In a comment, explain what this has to do with git bisect.
#
# Hints:
#   - Look in the middle. If it's good there, the bug is in the second half.
#
# You're done when:
#   - At most 10 calls are needed.

import random

random.seed(7)
broken_step = random.randint(1, 1000)
calls = {"count": 0}


def state_after(n):
    calls["count"] += 1
    return "bad" if n >= broken_step else "good"

# Write your code below
