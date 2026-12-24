# Topic 09 - Bonus: A confusion table in one line
#
# What to do:
#   1. Build a dict: (expected, predicted) to number of cases, with a comprehension.
#   2. Build from it the accuracy per expected label.
#   3. Then write the same thing with a loop. Decide which version you'd rather read in a review, and give a reason in a comment.
#
# Hints:
#   - pairs = list(zip(expected, predicted)), and pairs.count(p) counts one pair.
#   - set(pairs) gives you every pair once.
#
# You're done when:
#   - ("spam", "ham") appears once, and the accuracy for spam is 0.667.

expected = ["spam", "ham", "spam", "ham", "spam", "ham"]
predicted = ["spam", "ham", "ham", "ham", "spam", "spam"]

# Write your code below
