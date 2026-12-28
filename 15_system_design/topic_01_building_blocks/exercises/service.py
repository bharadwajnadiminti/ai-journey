# Topic 1 - Exercise 4: Survive the outage
#
# 1. service.py: question -> search -> model -> answer. Dependencies as interchangeable functions, with simulated times.
# 2. Build in: timeouts with a common remaining time, one retry with jitter, circuit breaker, bulkhead, fallbacks (second model, results without an answer).
# 3. chaos.py switches on: 30% errors, 20 seconds of delay, complete failure, empty answers, answers in the wrong format.
# 4. For each disturbance, 500 requests: share of useful answers, share of limited answers, p95.
# 5. Set an SLO and calculate how much of the monthly error budget a disturbance of 20 minutes uses up.
# 6. runbook.md: for each alarm, what does one see, what does one do first?

# Write your code below
