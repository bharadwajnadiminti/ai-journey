# Topic 3 - Exercise 2: A cache with a limit and an expiry time
#
# Write your code in place of the three dots, and keep the names.

class TTLCache:
    """An LRU cache whose entries are valid for less than ttl seconds after put. Reading doesn't extend the time.

    It counts in the attributes hits, misses, evictions (had to go because it was full)
    and expired (asked for, but too old: it's removed, and it's also a miss).
    """

    def __init__(self, capacity: int, ttl: float):
        ...

    def get(self, key, now: float):
        """The value, or None."""
        ...

    def put(self, key, value, now: float) -> None:
        ...
