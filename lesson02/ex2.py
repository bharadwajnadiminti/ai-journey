# Lesson 2 - Ex 2: Batch token report (for loops)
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

heavy_requests = 0
total_tokens = 0

for counter , token_count in enumerate(token_counts, start=1):
    total_tokens += token_count

    if token_count > 3000 :
        heavy_requests += 1
        print(f"Request #{counter} is heavy: {token_count} tokens")

print(f"the average tokens per request : {total_tokens/len(token_counts):.1f}")