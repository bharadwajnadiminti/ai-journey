# Topic 34 - Exercise 4: Find duplicate documents
#
# What to do:
#   1. Calculate the cosine similarity of all the documents with each other in one step.
#   2. Print all the pairs with a similarity above 0.98, each pair only once and no document with itself.
#   3. How much memory would the result need for 100,000 documents? Calculate it, and suggest in a comment what to do instead.
#
# Hints:
#   - After normalising: similarities = v @ v.T
#   - np.triu(matrix, k=1) only keeps the part above the diagonal. np.argwhere finds the positions.
#
# You're done when:
#   - The planted pairs (3, 17) and (5, 40) are found, and no others.

import numpy as np

rng = np.random.default_rng(1)
vectors = rng.normal(size=(50, 32))
vectors[17] = vectors[3] * 2 + rng.normal(scale=0.01, size=32)
vectors[40] = vectors[5] + rng.normal(scale=0.05, size=32)

# Write your code below
