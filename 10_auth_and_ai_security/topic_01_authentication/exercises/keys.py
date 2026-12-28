# Topic 1 - Exercise 3: An API with keys
#
# 1. Create a key: prefix, random part, shown once, saved as a hash. Name, rights, expiry date, last use.
# 2. Endpoint POST /v1/answer checks the key from the header Authorization: Bearer.
# 3. Two rights: "answer" and "usage:read". Limits per key: requests per minute and a budget per month in cents.
# 4. Exchange without an interruption: old and new are valid at the same time for 7 days.
# 5. A page as text: all keys of a customer with prefix, last use, consumption. Mark those unused for 90 days.
# 6. Tests: wrong, expired, revoked, without the right, budget used up (which status code each time?).

# Write your code below
