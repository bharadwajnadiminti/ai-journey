# Topic 9 - Exercise 2: Agents that work for hours
#
# 1. API: start, status, events as a stream, cancel, approve. The work itself runs through a queue.
# 2. The state is saved after each step. Kill the worker in the middle. The task carries on, without doing anything twice.
# 3. Fair distribution: tenant A with 200 tasks doesn't block tenant B.
# 4. Limits per task and per tenant: steps, costs, duration.
# 5. Costs and duration per tenant as a table.
# 6. In ex2.md: which AWS services would you take for which part, and why? Two alternatives for the runtime.

# Write your code below
