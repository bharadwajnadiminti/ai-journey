# Topic 2 - Exercise 2: Enterprise search in miniature
#
# 1. Two simulated sources with 500 documents each: folders with groups, nested groups, versions, deletions.
# 2. A connector for each: everything, changes since a time, deletions, rights. Carries on after an interruption.
# 3. Index with hybrid search and rights in the filter. SQLite or PostgreSQL is enough.
# 4. Tests: a changed right without a new embedding, a deleted document disappears, a protection against mass deletion,
#    30 people x 30 secret documents = 0 hits, a withdrawn group membership takes effect within the agreed time.
# 5. "No access" and "doesn't exist" look the same to the user.
# 6. design.md: what would be different with 50 million documents? At least five points with a reason.

# Write your code below
