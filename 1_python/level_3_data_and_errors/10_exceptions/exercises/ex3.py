# Topic 10 - Exercise 3: Retry with a limit
#
# What to do:
#   1. Write call_with_retry(function, attempts=3).
#   2. It repeats after a TimeoutError. After the last attempt, it passes the error on.
#   3. Any other error isn't repeated.
#   4. It prints a line for every failed attempt.
#   5. Show three cases: works at the third attempt, never works, and a ValueError that isn't repeated.
#
# Hints:
#   - for attempt in range(1, attempts + 1), and return straight away when it works.
#   - A bare raise passes on the current error.
#
# You're done when:
#   - The three cases need 3, 3 and 1 attempts.

calls = {"count": 0}


def works_the_third_time():
    calls["count"] += 1
    if calls["count"] < 3:
        raise TimeoutError("model is overloaded")
    return "RAG adds documents to the prompt."


def never_works():
    raise TimeoutError("still overloaded")


def wrong_input():
    raise ValueError("prompt is empty")

# Write your code below
