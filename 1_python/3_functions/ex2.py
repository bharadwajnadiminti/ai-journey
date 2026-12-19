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

# ---- Solution ----

# Step 1: write the rules once, inside a function.
# Each `return` exits immediately, so plain `if`s are enough and the
# order of the checks is the priority.
def route_model(estimated_tokens: int, is_urgent: bool, user_tier: str = "free") -> str:
    """Pick a model name based on request size, urgency and user tier."""
    if estimated_tokens > 8000:
        return "large-context-model"
    if is_urgent:                      # a bool can be tested directly
        return "fast-model"
    if user_tier == "premium":
        return "best-model"
    return "cheap-model"


# Step 2: run every test case with one loop. Each tuple is unpacked
# straight into three variables.
for tokens, urgent, tier in test_cases:
    model = route_model(tokens, urgent, tier)
    print(f"{tokens} tokens | urgent={urgent} | tier={tier} -> {model}")

# Step 3: keyword arguments can come in any order, because each value is
# matched to its parameter by name.
model = route_model(user_tier="premium", is_urgent=False, estimated_tokens=100)
print(f"Keyword call -> {model}")      # best-model
