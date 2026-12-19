# Lesson 3 - Ex 2: Model router as a function (L2 Ex 1, done properly)
#
# Write  route_model(estimated_tokens, is_urgent, user_tier="free")
# that RETURNS the model name, using the same rules as L2 Ex 1:
#   1. estimated_tokens > 8000   -> "large-context-model"
#   2. is_urgent is True         -> "fast-model"
#   3. user_tier == "premium"    -> "best-model"
#   4. anything else             -> "cheap-model"
#
# Then run it on all these cases with ONE for loop (no copy-pasting!):
test_cases = [
    (9500, False, "free"),
    (1200, True, "premium"),
    (300, False, "premium"),
    (300, False, "free"),
]
# Print one line per case, e.g.
#   9500 tokens | urgent=False | tier=free -> large-context-model
#
# Also call it once with keyword arguments only, in a different order:
#   route_model(user_tier="premium", is_urgent=False, estimated_tokens=100)
#
# Hints:
#   - Unpack each tuple straight in the loop:  for tokens, urgent, tier in test_cases:
#   - You can "return" from inside each if-branch.

# Write your code below

def route_model(estimated_tokens, is_urgent, user_tier="free"):

    if estimated_tokens > 8000:
        return "large-context-model"

    elif is_urgent is True:
        return "fast-model"

    elif user_tier == "premium":
        return "best-model"

    else:
        return "cheap-model"

# Run all test cases using one loop
for tokens, urgent, tier in test_cases:

    model = route_model(tokens, urgent, tier)

    print(f"{tokens} tokens | urgent={urgent} | tier={tier} -> {model}")


# Keyword arguments in a different order
print(route_model(
    user_tier="premium",
    is_urgent=False,
    estimated_tokens=100
))
