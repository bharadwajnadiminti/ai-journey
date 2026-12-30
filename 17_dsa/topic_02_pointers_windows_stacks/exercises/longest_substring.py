# Topic 2 - Exercise 2: A rate limiter and other windows
#
# 1. Solve Longest Substring Without Repeating Characters and Longest Repeating Character Replacement.
# 2. class RateLimiter(max_requests, max_tokens, window_seconds) with allow(user, tokens, now) -> bool.
#    Both limits apply in the last window_seconds, per user. Old entries are removed. The running total isn't recalculated.
# 3. retry_after(user, tokens, now): how many seconds until this request would be allowed?
# 4. Tests: exactly at the limit, one above, exactly at the edge of the window, two users, a single request larger than the limit.
# 5. Test with 100,000 random requests against a simple version that adds up everything each time.
#
# Write your code in place of the three dots, and keep the names.

def longest_substring(text: str) -> int:
    """The length of the longest section without a repeated character. "abcabcbb" gives 3."""
    ...
