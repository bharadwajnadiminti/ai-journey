# Topic 1 - Exercise 2: Three decorators (functions as values, wraps, decorators with settings)
#
# 1. log_call
#    Prints the function name and its arguments before the call, and the result after it:
#        -> count_tokens args=('What is RAG?',) kwargs={}
#        <- count_tokens returned 3
#    Then returns the result.
#
# 2. count_calls
#    Counts how often the function was called. The counter is stored on the wrapper itself:
#        ask_model.calls   -> 0, 1, 2, ...
#
# 3. fallback(answer)
#    A decorator WITH a setting. If the function raises a ConnectionError, it prints the name
#    of the function and the error, and returns `answer` instead. So the user gets a friendly
#    text and not a crash. Other errors (for example ValueError) must NOT be caught.
#
# Then:
#   1. Put @log_call on count_tokens below and call it once.
#      Print count_tokens.__name__ and count_tokens.__doc__. Both must still be right.
#   2. Put @count_calls on a function of your own, call it three times, and print the count.
#   3. Put @fallback("Please try again in a minute.") on flaky_model and call it three times.
#      It fails twice and then works.
#   4. Write a function that always raises ValueError, use @fallback("never shown") on it, and
#      show with try/except outside that the error still arrives.
#   5. In a comment, write @fallback("Please try again in a minute.") above def flaky_model
#      in the long form, without the @ sign.
#
# Hints:
#   - Start each decorator from the standard shape in the notes (section 7).
#   - Functions can have attributes: wrapper.calls = 0 goes AFTER the wrapper is defined
#     and before you return it.
#   - fallback needs three layers: settings, function, arguments. The notes show this shape
#     with retry (section 9).

attempts = {"count": 0}


def count_tokens(text):
    """Rough token estimate: 4 characters per token."""
    return len(text) // 4


def flaky_model(prompt):
    attempts["count"] += 1
    if attempts["count"] < 3:
        raise ConnectionError("service busy")
    return f"answer to: {prompt}"


# Write your code below
