# Topic 22 - Exercise 4: Combine three sources
#
# What to do:
#   1. Go through all three lists one after the other with chain, without creating a new list.
#   2. Take only the first 5 elements of an endless generator with islice.
#   3. Compare each score with the one before it with pairwise, and print the differences.
#   4. Build the running total of the costs with accumulate. Print after which call the budget is exceeded.
#
# Hints:
#   - from itertools import accumulate, chain, count, islice, pairwise
#
# You're done when:
#   - The differences are 0.05, -0.02 and 0.09, and the budget is exceeded after call 4.

from_wiki = ["w1", "w2"]
from_mail = ["m1"]
from_chat = ["c1", "c2"]
weekly_scores = [0.80, 0.85, 0.83, 0.92]
costs = [2, 5, 1, 4, 3]
budget = 10

# Write your code below
