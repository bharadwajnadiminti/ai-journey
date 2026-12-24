# Topic 06 - Exercise 4: A wrapper that passes everything on
#
# What to do:
#   1. Write call_with_log(function, *args, **kwargs).
#   2. It prints the name of the function and all the arguments, calls the function, prints the result and returns it.
#   3. Use it for both functions below, once with arguments by position and once by name.
#   4. Explain in a comment why the wrapper doesn't need to know the arguments of the functions.
#
# Hints:
#   - function.__name__ is the name as text.
#   - Collect with * and ** in the def line, and pass on with * and ** in the call.
#
# You're done when:
#   - call_with_log(cost, 1000, price=3.0) prints and returns 0.003.

def cost(tokens, price=1.0):
    return tokens * price / 1_000_000


def join_chunks(*chunks, separator="\n"):
    return separator.join(chunks)

# Write your code below
