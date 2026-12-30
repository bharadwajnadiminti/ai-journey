# Topic 2 - Exercise 2: A rate limiter and other windows
#
# Write your code in place of the three dots, and keep the names.

class RateLimiter:
    """At most max_requests and at most max_tokens in the last window_seconds, separately for each user.

    A request from exactly window_seconds ago doesn't count any more. The times never go backwards.
    """

    def __init__(self, max_requests: int, max_tokens: int, window_seconds: float):
        ...

    def allow(self, user: str, tokens: int, now: float) -> bool:
        """True and counted if both limits are kept. A request that's refused doesn't count."""
        ...

    def retry_after(self, user: str, tokens: int, now: float) -> float | None:
        """Seconds until this request would be allowed, 0 if it's allowed now, None if it can never be allowed."""
        ...
