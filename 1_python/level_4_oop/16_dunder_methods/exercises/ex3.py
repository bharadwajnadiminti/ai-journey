# Topic 16 - Exercise 3: Equal and unique
#
# What to do:
#   1. Write a class Source(file, page). Two sources are equal if the file name (ignoring upper and lower case) and the page are the same.
#   2. Make sure that they can be used in a set and as keys in a dict.
#   3. Remove the duplicates from the list below, and count how often each source was used.
#   4. Sort the sources by file and then by page, without key=.
#   5. Explain in a comment what happens if __hash__ uses fields that __eq__ ignores.
#
# Hints:
#   - Use the same tuple in __eq__, __hash__ and __lt__. Put it into a method _key().
#
# You're done when:
#   - 3 different sources are left.

raw = [("HR.pdf", 2), ("it.pdf", 1), ("hr.pdf", 2), ("hr.pdf", 1), ("IT.pdf", 1)]

# Write your code below
