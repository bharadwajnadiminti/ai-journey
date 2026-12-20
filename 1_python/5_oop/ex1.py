# Lesson 5 - Ex 1: TokenBudget class (classes, __init__, self, methods)
#
# Build a class that tracks how many tokens a user has spent against a limit.
#
#   class TokenBudget:
#     __init__(self, user, limit)
#         - store user and limit, and start used at 0
#         - raise ValueError if limit is not positive
#     spend(self, tokens)
#         - raise ValueError if tokens is negative
#         - raise ValueError if spending would go OVER the limit (don't change `used` then)
#         - otherwise add tokens to used
#     remaining(self)      -> tokens left
#     percent_used(self)   -> used / limit as a float between 0 and 1
#     __str__(self)        -> e.g.  "asha: 400/1000 tokens used (40.0%)"
#
# Then:
#   1. Create budgets for two users with limits 1000 and 500.
#   2. Spend 400 for the first user and 450 for the second. Print both with print().
#   3. Try to spend 100 more for the second user inside try/except and print the error.
#   4. Show that the second user's `used` did NOT change after the failed spend.
#   5. Try TokenBudget("x", 0) inside try/except and print the error.
#
# Hints:
#   - Every method's first parameter is self. Read/write data with self.used, self.limit.
#   - Check the "would go over" case BEFORE you add: if self.used + tokens > self.limit
#   - In __str__, format the percentage with :.1%

# Write your code below

