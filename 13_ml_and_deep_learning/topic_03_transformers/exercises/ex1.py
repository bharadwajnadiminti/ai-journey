# Topic 3 - Exercise 1: Attention by hand
#
# 1. On paper: 3 tokens, 2 dimensions, invented Q, K, V. Calculate shares and result, then check with NumPy.
# 2. attention(q, k, v, mask) with NumPy, and test it against scaled_dot_product_attention from PyTorch.
# 3. Several heads, without a loop over the heads.
# 4. Prove with a test: with the causal mask, a change in the last token doesn't change any earlier output.
# 5. Show that without positions, the order doesn't matter.
# 6. In ex1.md: explain it in 10 sentences to somebody who can program but doesn't know ML. Then read it aloud.

# Write your code below
