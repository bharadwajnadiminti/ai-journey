# Topic 32 - Bonus: A safe usage tracker
#
# What to do:
#   1. Write a class UsageTracker that many threads can use at the same time: add(model, tokens) and report().
#   2. report() returns the number of calls and the tokens for each model. It must never show a half-finished state.
#   3. Test it with 20 threads and 1,000 calls each. The sum must be exact.
#   4. Add a budget: add raises an error if it would be exceeded, and even with 20 threads, it's never exceeded by a single token.
#
# Hints:
#   - Checking and adding have to be under the same lock.
#   - report() should return a copy and not the inner dict.
#
# You're done when:
#   - 20,000 calls are counted, and the budget is never exceeded, not even in 10 runs.

# Write your code below
