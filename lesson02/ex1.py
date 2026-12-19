# Lesson 2 - Ex 1: Model router (if / elif / else)
#
# Real AI apps send each request to a different model to save money.
# Write the routing rules below and test them on the 3 cases given.
#
# Rules, checked in THIS order:
#   1. estimated_tokens > 8000           -> "large-context-model"
#   2. is_urgent is True                 -> "fast-model"
#   3. user_tier == "premium"            -> "best-model"
#   4. anything else                     -> "cheap-model"
#
# Print one line per case, like:
#   Case 1: 9500 tokens, urgent=False, tier=free -> large-context-model
#
# Test cases (run your rules on each one):
#   Case 1: estimated_tokens = 9500, is_urgent = False, user_tier = "free"
#   Case 2: estimated_tokens = 1200, is_urgent = True,  user_tier = "premium"
#   Case 3: estimated_tokens = 300,  is_urgent = False, user_tier = "premium"
#
# Question to answer in a comment: in Case 2 two rules match. Which one wins, and why?
#
# Hints:
#   - Only the FIRST true branch of an if/elif chain runs.
#   - For now it's fine to copy the if-block 3 times. In Lesson 3 (functions)
#     you'll learn how to write it once.

# Write your code below


# Case 1
estimated_tokens = 9500
is_urgent = False
user_tier = "free"

if estimated_tokens > 8000:
    model = "large-context-model"
elif is_urgent is True:
    model = "fast-model"
elif user_tier == "premium":
    model = "best-model"
else:
    model = "cheap-model"

print(f"Case 1: {estimated_tokens} tokens, urgent={is_urgent}, tier={user_tier} -> {model}")


# Case 2
estimated_tokens = 1200
is_urgent = True
user_tier = "premium"

if estimated_tokens > 8000:
    model = "large-context-model"
elif is_urgent is True:
    model = "fast-model"
elif user_tier == "premium":
    model = "best-model"
else:
    model = "cheap-model"

print(f"Case 2: {estimated_tokens} tokens, urgent={is_urgent}, tier={user_tier} -> {model}")


# Case 3
estimated_tokens = 300
is_urgent = False
user_tier = "premium"

if estimated_tokens > 8000:
    model = "large-context-model"
elif is_urgent is True:
    model = "fast-model"
elif user_tier == "premium":
    model = "best-model"
else:
    model = "cheap-model"

print(f"Case 3: {estimated_tokens} tokens, urgent={is_urgent}, tier={user_tier} -> {model}")


# Answer: Case 2 matches both urgent and premium rules.
# The urgent rule wins because it appears before the premium rule.
# Only the first matching branch in an if/elif chain executes.
