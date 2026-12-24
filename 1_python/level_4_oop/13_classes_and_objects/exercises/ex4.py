# Topic 13 - Exercise 4: From functions to a class
#
# What to do:
#   1. The code below passes the same dict to every function. Turn it into a class Cache.
#   2. It has the methods get(prompt), put(prompt, answer) and stats().
#   3. Upper and lower case and spaces at the ends make no difference to the key.
#   4. Two caches must be independent of each other. Show that.
#
# Hints:
#   - Put the cleaning of the key into its own method, _key(prompt).
#
# You're done when:
#   - "What is RAG?" and "  what is rag? " count as the same prompt.

def make_cache():
    return {"data": {}, "hits": 0, "misses": 0}


def cache_get(cache, prompt):
    key = prompt.strip().lower()
    if key in cache["data"]:
        cache["hits"] += 1
        return cache["data"][key]
    cache["misses"] += 1
    return None


def cache_put(cache, prompt, answer):
    cache["data"][prompt.strip().lower()] = answer

# Write your code below
