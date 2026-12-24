# Topic 02 - Exercise 4: A receipt with aligned columns
#
# What to do:
#   1. Print a table with the columns model, tokens and cost for the three requests below.
#   2. The names are aligned on the left, the numbers on the right.
#   3. Tokens have a thousands separator, costs have 4 decimal places.
#   4. Print a line with the total at the end.
#
# Hints:
#   - f"{name:<10}" fills up to 10 characters on the right, f"{number:>10,}" on the left.
#
# You're done when:
#   - All the columns are exactly below each other, including the total.

name_1, tokens_1, cost_1 = "small", 1250, 0.00125
name_2, tokens_2, cost_2 = "medium", 18400, 0.0552
name_3, tokens_3, cost_3 = "large", 7, 0.0001

# Write your code below
