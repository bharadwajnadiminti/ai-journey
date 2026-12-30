# Topic 2 - Exercise 3: Stacks, up to repairing JSON
#
# 1. Solve Valid Parentheses and Daily Temperatures.
# 2. repair(text): completes cut-off JSON, so that json.loads works. Close open brackets and strings in the right order.
# 3. Brackets inside strings and escaped quotation marks don't count.
# 4. Remove what can't be completed: a comma at the end, a key without a value, a half `tru` or `nul`.
# 5. Test: take 20 valid JSON texts, cut each one at EVERY position, and check that repair returns something that json.loads accepts (or a clear error for an empty beginning).
# 6. Check that nothing is invented: every value in the result was in the original, or is the beginning of one.
#
# Write your code in place of the three dots, and keep the names.

def is_valid(text: str) -> bool:
    """Is every bracket of (), [] and {} closed in the right order? "([])" gives True, "([)]" gives False."""
    ...
