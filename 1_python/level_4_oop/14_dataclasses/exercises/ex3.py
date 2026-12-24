# Topic 14 - Exercise 3: A grid of experiments
#
# What to do:
#   1. Write a frozen dataclass RunConfig with model, temperature and top_k.
#   2. Create a baseline, and three variants with replace. Each variant changes exactly one field.
#   3. Store the accuracies in a dict with the config as the key.
#   4. Print the difference from the baseline for each variant, for example "top_k=10: +0.03".
#   5. Try to change the baseline and catch the error.
#
# Hints:
#   - Compare two configs field by field: asdict(a) and asdict(b).
#   - f"{value:+.2f}" always shows the sign.
#
# You're done when:
#   - Each line names only the field that's different.

accuracies = [0.84, 0.87, 0.82, 0.85]      # baseline, variant 1, 2, 3

# Write your code below
