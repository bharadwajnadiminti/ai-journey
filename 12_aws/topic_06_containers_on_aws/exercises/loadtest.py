# Topic 6 - Exercise 3: The right scaling
#
# 1. A model stand-in that answers after 8 seconds and streams. Each task manages 20 at the same time.
# 2. Load: 5 requests per second, after 5 minutes 25, after 15 minutes back to 5.
# 3. Version A: target tracking to 60% CPU. Version B: requests per target. Version C: your own metric, open streams per task.
# 4. Measure: number of tasks over time, p95, errors, costs.
# 5. Scaling down must not cut off any stream. Prove it.
# 6. In ex3.md: a diagram with all three, and your settings with reasons.

# Write your code below
