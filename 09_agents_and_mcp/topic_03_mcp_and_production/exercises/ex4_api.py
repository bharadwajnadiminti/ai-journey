# Topic 3 - Exercise 4: Survive the crash
#
# 1. POST /runs returns a run_id immediately, GET /runs/{id} shows progress, POST /runs/{id}/stop stops it.
# 2. Workers fetch runs from a table or Redis. State after each step. Effects with a key.
# 3. A test kills the worker at a random step (100 times). No effect twice, no run lost.
# 4. Limits per run, user and day, and an emergency switch that works within 5 seconds.
# 5. An audit log that recognises changes. Write a function that answers "who did what for whom on this day?"

# Write your code below
