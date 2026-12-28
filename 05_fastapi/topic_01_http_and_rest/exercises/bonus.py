# Topic 1 - Bonus: A client for your API
#
# class ArticleClient(base_url, api_key, timeout=10)
#   create, get, list, update, delete
#
# 1. Turns the error codes into exceptions: NotFound, InvalidInput, Conflict, ServerError.
# 2. Repeats up to three times for 429, 503 and lost connections, respects Retry-After, and never repeats
#    a POST without an Idempotency-Key.
# 3. list() is a generator that loads further pages by itself.
# 4. Tests without a network: pass a transport to httpx.

# Write your code below
