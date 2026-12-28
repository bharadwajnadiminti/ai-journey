# Topic 5 - Exercise 3: A pipeline that knows its order
#
# 1. Solve Course Schedule and Course Schedule II.
# 2. class Pipeline: step(name, needs, seconds). Errors: unknown name, cycle. With a cycle, name the steps involved in order.
# 3. plan(): the steps in groups that may run at the same time.
# 4. run(): really runs with asyncio (sleep as a stand-in), each step starts as soon as its last prerequisite is finished, at most 3 at the same time.
# 5. If a step fails, the ones that depend on it are skipped, the others continue. At the end, a report.
# 6. critical_path(): the longest chain of durations. With an unlimited number of workers, it can't get faster than that.
# 7. Example with 14 steps. Compare: one after the other, 3 at the same time, critical path.

# Write your code below
