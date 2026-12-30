# Topic 3 - Exercise 2: A cache with a limit and an expiry time
#
# 1. LRUCache(capacity) with get and put, both in O(1): your own doubly linked list plus a dictionary.
# 2. A second version with collections.OrderedDict in at most 12 lines.
# 3. Test both against each other with 100,000 random operations.
# 4. TTLCache: entries additionally expire after ttl seconds. The time comes from outside (parameter now), so that tests don't have to wait.
# 5. Counters for hits, misses, evictions and expired ones.
# 6. Simulate 50,000 requests for embeddings with 5,000 texts, of which a few are very frequent. Print the hit rate for capacities of 100, 500, 1,000, 2,000.
#
# Write your code in place of the three dots, and keep the names.

class LRUCache:
    """Holds at most `capacity` entries. If it's full, the one that wasn't used for the longest time has to go."""

    def __init__(self, capacity: int):
        ...

    def get(self, key):
        """The value, or None. Reading counts as using."""
        ...

    def put(self, key, value) -> None:
        """Stores or replaces a value. Writing counts as using."""
        ...


class ShortLRUCache:
    """The same with collections.OrderedDict."""

    def __init__(self, capacity: int):
        ...

    def get(self, key):
        ...

    def put(self, key, value) -> None:
        ...
