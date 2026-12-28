# Topic 3 - Exercise 1: The robust client
#
# RobustLLM(models, attempts, time_budget, breaker)
#
# 1. Repeats only temporary errors, with growing random pauses, and respects retry_after.
# 2. A time budget for the whole request, including pauses and the second model.
# 3. A circuit breaker for each model.
# 4. Falls back to the next model, and marks the answer as degraded.
# 5. The end reasons max_tokens and refusal are cases of their own, not successes.
# Simulate a day: 1,000 calls. From 300 to 500, the main model fails completely; otherwise 2 percent of the
# calls fail temporarily. Clock and sleep are passed in, so that it runs in a second.
# Print: answered, degraded, failed, calls to the main model during the outage, p95 of the waiting time.

# Write your code below
