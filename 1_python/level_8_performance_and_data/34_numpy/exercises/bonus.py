# Topic 34 - Bonus: Sort by meaning
#
# What to do:
#   1. Write k-means yourself: choose k starting points, assign each vector to the nearest one, move each point to the centre of its group, and repeat until nothing changes.
#   2. Use no loop over the individual vectors.
#   3. Test it with the three groups of points below.
#   4. Deal with the case in which a group becomes empty.
#   5. What could you use this for with the questions of your users? Write two sentences.
#
# Hints:
#   - distances = np.linalg.norm(points[:, None] - centres[None], axis=2) has the shape (number, k).
#
# You're done when:
#   - It ends after a few rounds, and the three groups have 30 points each. (With an unlucky start, try another seed, and explain why this can happen.)

import numpy as np

rng = np.random.default_rng(3)
points = np.vstack([rng.normal(loc=c, scale=0.4, size=(30, 2)) for c in [(0, 0), (5, 5), (0, 5)]])

# Write your code below
