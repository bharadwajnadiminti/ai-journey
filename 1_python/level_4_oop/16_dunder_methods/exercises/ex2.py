# Topic 16 - Exercise 2: Adding up token usage
#
# What to do:
#   1. Write a class Usage(input_tokens, output_tokens).
#   2. Usage + Usage gives a new Usage with both sums. The originals stay the same.
#   3. Usage * 30 gives thirty times the usage, for a forecast.
#   4. sum(usages) works.
#   5. Usage + "text" raises a TypeError, without you raising it yourself.
#
# Hints:
#   - sum starts with 0, so 0 + usage is calculated first. That's __radd__.
#   - Return NotImplemented for types that you don't know.
#
# You're done when:
#   - The sum of the three below is 4500 and 1150.

data = [(1200, 300), (800, 150), (2500, 700)]

# Write your code below
