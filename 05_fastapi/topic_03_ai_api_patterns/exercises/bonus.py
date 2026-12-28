# Topic 3 - Bonus: The service under load
#
# 1. A service with /ask (fake model: 1 to 3 seconds), /health/live, /health/ready, a time budget,
#    a limit for requests at the same time, and a clean stop.
# 2. A load test with asyncio and httpx: 10, 50, 200 and 500 users at the same time. For each step:
#    requests per second, p50, p95, share of errors by status code.
# 3. Break it on purpose, and measure again each time:
#      - a connection pool with 5 places that's held during the whole answer
#      - no limit for requests at the same time
#      - the model needs 30 seconds instead of 2
# 4. In bonus.md: a table with all results, the bottleneck in each case, and your three settings for
#    production, each with a reason.

# Write your code below
