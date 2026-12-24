# Topic 05 - Exercise 4: Which documents changed?
#
# What to do:
#   1. Yesterday's and today's index are given as dicts: file name to version.
#   2. Print four sorted lists: new files, deleted files, changed files and unchanged files.
#   3. Use sets for new and deleted.
#
# Hints:
#   - d.keys() can be used like a set: today.keys() - yesterday.keys().
#   - For "changed", look at the names that are in both, and compare the versions.
#
# You're done when:
#   - new: faq.pdf, deleted: old.pdf, changed: hr.pdf, unchanged: it.pdf

yesterday = {"hr.pdf": 3, "it.pdf": 1, "old.pdf": 7}
today = {"hr.pdf": 4, "it.pdf": 1, "faq.pdf": 1}

# Write your code below
