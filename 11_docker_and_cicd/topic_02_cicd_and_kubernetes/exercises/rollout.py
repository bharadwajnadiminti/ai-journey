# Topic 2 - Exercise 3: Rolling out a prompt
#
# 1. Configuration with stable, canary and percent. Stable distribution by user ID.
# 2. A simulation: 20,000 requests, each version with its own error rate, duration, feedback and costs.
# 3. Stages 1, 5, 25, 100%. Between them, the comparison with rules set beforehand: continue, wait, or back.
# 4. Four scenarios: equally good, clearly worse, only worse for Hindi, only more expensive.
#    Does your rule find the third one?
# 5. How many requests does each stage need until a difference of 2 percentage points is certain? Compute it.
# 6. Tests: a user never changes back and forth, 0% is really 0, going back works within one request.

# Write your code below
