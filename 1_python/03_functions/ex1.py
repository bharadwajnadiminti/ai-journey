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

# ---- Solution ----

import math


# Step 1: the core helper. len(text) / 4 can be a decimal, so round UP:
# a partial token still costs a whole token.
def estimate_tokens(text: str, chars_per_token: int = 4) -> int:
    """Estimate how many tokens a piece of text uses, rounding up."""
    return math.ceil(len(text) / chars_per_token)


# Step 2: reuse estimate_tokens instead of repeating the maths.
# If the estimate rule ever changes, only one function needs editing.
def fits_in_context(text: str, context_limit: int) -> bool:
    """Return True if the text's estimated tokens fit within the limit."""
    return estimate_tokens(text) <= context_limit


# Step 3: test the functions. They return values; printing happens out here.
print(f"estimate_tokens('Hello')                    -> {estimate_tokens('Hello')}")       # 5/4 = 1.25 -> 2
print(f"estimate_tokens('Hello', chars_per_token=2) -> {estimate_tokens('Hello', chars_per_token=2)}")  # 2.5 -> 3
print(f"estimate_tokens('')                         -> {estimate_tokens('')}")            # empty text = 0 tokens
print(f"fits_in_context('a' * 200, 50)              -> {fits_in_context('a' * 200, 50)}")  # exactly 50 -> True
print(f"fits_in_context('a' * 201, 50)              -> {fits_in_context('a' * 201, 50)}")  # 50.25 -> 51 -> False
