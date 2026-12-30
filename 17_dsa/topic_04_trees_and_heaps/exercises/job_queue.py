# Topic 4 - Exercise 4: A queue for LLM jobs
#
# 1. Solve Kth Largest Element and Last Stone Weight in heap_tasks.py, and Find Median from Data Stream in median.py.
# 2. class JobQueue: add(job, priority, now), next(now), cancel(job). Equal priority: in the order of arrival.
# 3. Ageing: every 60 seconds of waiting improves the priority by one level.
# 4. simulate.py: 5,000 jobs with random arrivals and durations, 4 workers. Print the median, p95 and maximum of the waiting time per priority, with and without ageing.
# 5. The current median of the waiting time comes from your median class.
# 6. Tests: order, cancelling, a tie, an empty queue, ageing overtakes.
#
# Write your code in place of the three dots, and keep the names.

class JobQueue:
    """The most important job first. Priority 1 is more important than priority 2."""

    def __init__(self, ageing: bool = True):
        """With ageing, every 60 seconds of waiting improve the priority by one level."""
        ...

    def add(self, job: str, priority: int, now: float) -> None:
        ...

    def next(self, now: float) -> str | None:
        """Takes out the job that's next, or None. With equal priority, the one that arrived first."""
        ...

    def cancel(self, job: str) -> bool:
        """False if the job isn't waiting."""
        ...
