# Topic 1 - Exercise 6: Batch token report (for loops)
#
# token_counts holds the tokens used by each request in a batch job.
#
# Using a for loop (no sum() or max() allowed for this one!):
#   1. Compute the total tokens.
#   2. Print every request that used MORE than 3000 tokens, with its position,
#      like:  Request #3 is heavy: 4000 tokens   (number requests from 1, not 0)
#   3. Count how many heavy requests there were.
#   4. Print the average tokens per request (1 decimal).
#
# Hints:
#   - Start with total = 0 before the loop and add inside it.
#   - enumerate(token_counts, start=1) gives you (position, value) pairs.

token_counts = [1200, 850, 4000, 300, 2500, 6100, 3000]

# Write your code below
