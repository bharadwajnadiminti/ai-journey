# Topic 4 - Exercise 4: A queue for LLM jobs
#
# 1. Solve Kth Largest Element, Last Stone Weight, Find Median from Data Stream.
# 2. class JobQueue: add(job, priority, now), next(now), cancel(job). Equal priority: in the order of arrival.
# 3. Ageing: every 60 seconds of waiting improves the priority by one level.
# 4. simulate.py: 5,000 jobs with random arrivals and durations, 4 workers. Print the median, p95 and maximum of the waiting time per priority, with and without ageing.
# 5. The current median of the waiting time comes from your median class.
# 6. Tests: order, cancelling, a tie, an empty queue, ageing overtakes.

# Write your code below
