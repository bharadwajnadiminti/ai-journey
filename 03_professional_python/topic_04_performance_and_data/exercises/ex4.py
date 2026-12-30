# Topic 4 - Exercise 4: A small vector search (NumPy)
#
# Each row of vectors is the embedding of the document with the same position.
#
# 1. normalise(matrix)              every row gets the length 1, as in the notes. But here, a row
#                                   of only zeros must not cause a division by zero; it stays zeros.
# 2. search(query, vectors, k=2, min_score=0.2)
#                                   the k best as a list of (document, score), best first. Leave
#                                   out everything below min_score, so that a question that fits
#                                   nothing gets an empty list. No loop for the calculation.
# 3. search_filtered(query, vectors, allowed, k=2, min_score=0.2)
#                                   only documents whose department is in the set allowed.
# 4. recall_at_k(tests, k)          the share of test questions where the right document is
#                                   among the first k.
#
# Then:
#   1. Print the shape of vectors and of the scores.
#   2. Print the best two for "leave question".
#   3. The same search, but the user may only see "it" and "finance".
#      Why must the filter come BEFORE picking the best k, and not after it? (comment)
#   4. Search with np.array([-1.0, 0.0, 0.0]), a question that fits none of the documents.
#   5. Print recall_at_k for k=1 and k=3.
#
# Hints:
#   - np.linalg.norm(matrix, axis=1, keepdims=True)
#   - For the filter, build a mask: np.array([d in allowed for d in departments])
#     One way is to set the scores of all others to -np.inf.
#   - Turn NumPy numbers into normal ones with float() before you print them.

import numpy as np

documents = ["Leave policy", "Public holidays", "VPN setup", "Travel costs", "Empty page"]
departments = ["hr", "hr", "it", "finance", "hr"]
vectors = np.array([
    [0.9, 0.1, 0.1],
    [0.8, 0.0, 0.3],
    [0.0, 0.9, 0.1],
    [0.3, 0.1, 0.9],
    [0.0, 0.0, 0.0],
])

# question, its embedding, the right document
tests = [
    ("leave question", np.array([1.0, 0.1, 0.1]), "Leave policy"),
    ("vpn question", np.array([0.1, 1.0, 0.0]), "VPN setup"),
    ("holiday question", np.array([1.0, 0.0, 0.2]), "Public holidays"),
    ("hotel question", np.array([0.2, 0.0, 1.0]), "Travel costs"),
]

# Write your code below
