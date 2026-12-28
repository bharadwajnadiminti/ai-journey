# Topic 2 - Exercise 4: A gateway for several teams
#
# 1. FastAPI with the OpenAI interface for chat, with and without streaming. Behind it, two providers or local stand-ins.
# 2. Keys per team, stored as a hash. Aliases for models from a configuration.
# 3. Limits by tokens (token bucket), reserving and settling afterwards. 429 with Retry-After.
# 4. Usage events with a unique ID, evaluation by team, function and day. Monthly budget with a hint at 80% and a stop at 100%.
# 5. Switching over to the second provider on failure, with a circuit breaker.
# 6. Load test: one team sends 20 times as much. The p95 of the other teams changes by less than 20%.

# Write your code below
