# Topic 16 - Bonus: A small vector class
#
# What to do:
#   1. Write a class Vector that makes these work: v + w, v - w, v * 2, 2 * v, v @ w (dot product), abs(v) (length), v == w, len(v), v[0].
#   2. Compare floats in == with math.isclose.
#   3. Vectors of different lengths raise a ValueError with a clear message.
#   4. Write cosine(v, w) using only your own operators.
#
# Hints:
#   - 2 * v needs __rmul__, @ is __matmul__, abs() is __abs__.
#
# You're done when:
#   - cosine(Vector([3, 4]), Vector([6, 8])) is 1.0.

# Write your code below
