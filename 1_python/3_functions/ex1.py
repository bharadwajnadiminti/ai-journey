# Lesson 3 - Ex 1: Token helpers (your first functions)
#
# Write two functions:
#
#   estimate_tokens(text, chars_per_token=4)
#       Returns the estimated token count as an int, rounded UP.
#
#   fits_in_context(text, context_limit)
#       Returns True if the estimated tokens are <= context_limit, else False.
#       It must CALL estimate_tokens, not repeat its maths.
#
# Then test them:
#   - estimate_tokens("Hello")                       -> should be 2
#   - estimate_tokens("Hello", chars_per_token=2)    -> should be 3
#   - estimate_tokens("")                            -> what should this be?
#   - fits_in_context("a" * 200, 50)                 -> True or False?
#   - fits_in_context("a" * 201, 50)                 -> True or False?
# Print each result with a label.
#
# Hints:
#   - import math at the top; math.ceil() rounds up.
#   - Functions should RETURN values. Do the printing outside them.
#   - Add a one-line docstring under each def.

# Write your code below
import math

def estimate_tokens(text, chars_per_token=4):
    return math.ceil(len(text)/chars_per_token)

def fits_in_context(text, context_limit):
    return estimate_tokens(text) <= context_limit

print(estimate_tokens("Hello"))
print(estimate_tokens("Hello", chars_per_token=2))
print(estimate_tokens(""))
print(fits_in_context("a" * 200, 50))
print(fits_in_context("a" * 201, 50))