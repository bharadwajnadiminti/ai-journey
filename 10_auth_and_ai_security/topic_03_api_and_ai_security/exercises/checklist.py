# Topic 3 - Exercise 1: Attack your own API
#
# 1. Only against your own programs on your own computer.
# 2. The scanner reads /openapi.json and checks each endpoint: without a token, with a foreign ID, with an unknown field,
#    with 5 MB of text, with limit=1000000, with a text of the wrong type.
# 3. It also checks: a stack trace in errors, headers, CORS with a foreign origin, 200 requests in 10 seconds.
# 4. Output: a table with the endpoint, check, result, and how bad it is.
# 5. Repair everything that it finds. In ex1.md: before and after.

# Write your code below
