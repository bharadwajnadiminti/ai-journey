# Topic 34 - Exercise 3: Predict the shape
#
# What to do:
#   1. For each expression, first write in a comment which shape comes out, or whether there's an error.
#   2. Then check it.
#   3. Repair the ones with an error, so that something sensible comes out.
#
# Hints:
#   - Compare the shapes from the right. 1 fits everything.
#
# You're done when:
#   - You've explained every wrong prediction in one sentence.

import numpy as np

docs = np.ones((100, 8))
query = np.ones(8)
lengths = np.ones(100)

expressions = [
    "docs @ query",
    "docs * query",
    "docs / lengths",
    "docs.mean(axis=0)",
    "docs.mean(axis=1, keepdims=True)",
    "docs - docs.mean(axis=0)",
    "docs @ docs.T",
    "docs[:, None, :] - docs[None, :, :]",
    "docs[lengths > 5]",
]

# Write your code below
