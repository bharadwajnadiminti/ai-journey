# Topic 1 - Bonus: HNSW, one level higher
#
# 1. Each point gets a random highest level (each level with about a sixteenth of the points below it).
# 2. insert(point): from the top to the bottom, always to the nearest neighbour; on each level from its own
#    highest one down, connect it with the m nearest ones found.
# 3. search(query, k, ef): at the top with a single candidate, at the bottom with ef.
# 4. Compare with 10,000 points: exact search, only one level, several levels. Recall and share of the
#    points compared.
# 5. In bonus.md: explain in your own words why the levels help, and what happens if m is very small.

# Write your code below
