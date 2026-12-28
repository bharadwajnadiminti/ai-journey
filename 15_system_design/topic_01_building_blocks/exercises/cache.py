# Topic 1 - Exercise 3: A cache that doesn't lie
#
# 1. cached(key_parts, ttl, load): asynchronous, with a key from everything that influences the result.
# 2. Single flight: 500 simultaneous requests, one calculation.
# 3. Stale while revalidate: up to an hour after expiry, the old value is delivered and renewed in the background.
# 4. TTL with +-10% randomness. Errors aren't stored. "Doesn't exist" is stored for 30 seconds.
# 5. If the storage fails, everything continues without a cache, with at most 20 simultaneous calculations.
# 6. Tests for each point, among them: two tenants with the same question never get the same entry.
# 7. Numbers: hit rate, average and p95 for a skewed distribution of questions with 3 cache sizes.

# Write your code below
