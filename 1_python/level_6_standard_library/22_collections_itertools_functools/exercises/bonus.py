# Topic 22 - Bonus: A sliding window
#
# What to do:
#   1. Write a class RateLimiter(max_calls, seconds) with the method allow(now).
#   2. It returns True if fewer than max_calls calls were allowed in the last `seconds`, and otherwise False.
#   3. Calls that were refused don't count.
#   4. Keep the times in a deque, and remove the old ones from the left first.
#   5. Extend it so that each user has their own limit.
#
# Hints:
#   - Pass the time in as a number. Then you can test it without waiting.
#   - while times and times[0] <= now - seconds: times.popleft()
#
# You're done when:
#   - With max_calls=2 and seconds=10, the times 0, 1, 2, 10, 11, 11 give True, True, False, True, True, False.

# Write your code below
