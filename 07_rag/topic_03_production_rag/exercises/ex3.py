# Topic 3 - Exercise 3: Nobody sees too much
#
# 1. Two customers, four groups, 20 documents with rights. The user comes from a login (a function).
# 2. Filters in both searches, vectors and words, through one common function.
# 3. sync(source): new, changed, only rights changed, deleted. Rights and deletions first. A brake if more
#    than 10 percent would be deleted.
# 4. forget(document_id): index, word index, cache, stored answers. Returns a report.
# 5. Tests: a canary in each group, taking away a right between two questions, a cache with two users, the
#    check of rights fails (must refuse), the second customer never sees anything of the first.

# Write your code below
