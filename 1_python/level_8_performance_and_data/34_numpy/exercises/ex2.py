# Topic 34 - Exercise 2: Without a loop
#
# What to do:
#   1. Each row is a question, and each column is a model. The values are the scores.
#   2. Without for loops, calculate: the average per model, the best model for each question (as a number), and how many questions each model wins.
#   3. Set all the scores below 0.2 to 0, in a copy. The original stays the same.
#   4. Normalise each model so that its scores are between 0 and 1: (x - min) / (max - min).
#   5. Print the shape after every step.
#
# Hints:
#   - argmax(axis=1), np.bincount, np.where, min(axis=0)
#
# You're done when:
#   - The wins are [2 1 1], and part 4 has the shape (4, 3).

import numpy as np

scores = np.array([
    [0.9, 0.7, 0.1],
    [0.4, 0.8, 0.6],
    [0.5, 0.3, 0.9],
    [0.8, 0.6, 0.15],
])

# Write your code below
