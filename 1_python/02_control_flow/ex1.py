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

# ---- Solution ----

# Answer to the question: in Case 2 both rule 2 (urgent) and rule 3 (premium)
# match, but rule 2 wins. An if/elif chain runs only the FIRST branch that is
# True and skips the rest, so the order of the rules is their priority.

# Step 1: Case 1 inputs.
estimated_tokens = 9500
is_urgent = False
user_tier = "free"

# Step 2: apply the rules top to bottom.
if estimated_tokens > 8000:
    model = "large-context-model"
elif is_urgent:                      # a bool can be tested directly
    model = "fast-model"
elif user_tier == "premium":
    model = "best-model"
else:
    model = "cheap-model"

print(f"Case 1: {estimated_tokens} tokens, urgent={is_urgent}, tier={user_tier} -> {model}")

# Same rules for Case 2.
estimated_tokens = 1200
is_urgent = True
user_tier = "premium"

if estimated_tokens > 8000:
    model = "large-context-model"
elif is_urgent:
    model = "fast-model"
elif user_tier == "premium":
    model = "best-model"
else:
    model = "cheap-model"

print(f"Case 2: {estimated_tokens} tokens, urgent={is_urgent}, tier={user_tier} -> {model}")

# Same rules for Case 3.
estimated_tokens = 300
is_urgent = False
user_tier = "premium"

if estimated_tokens > 8000:
    model = "large-context-model"
elif is_urgent:
    model = "fast-model"
elif user_tier == "premium":
    model = "best-model"
else:
    model = "cheap-model"

print(f"Case 3: {estimated_tokens} tokens, urgent={is_urgent}, tier={user_tier} -> {model}")

# Copying the same block 3 times is exactly the problem functions solve.
# See 03_functions/ex2.py for the clean version.
