# Topic 20 - Exercise 3: All or nothing
#
# What to do:
#   1. Write a context manager transaction(data) for a dict. If the block ends without an error, the changes stay. If there's an error, the dict is exactly as it was before.
#   2. The error is passed on.
#   3. It must also work for changes inside nested values.
#
# Hints:
#   - Make a copy before the block. Is a shallow copy enough here?
#   - data.clear() and data.update(old) change the same object, which is important, because others have a name for it too.
#
# You're done when:
#   - After the failed block, index still has the version 1 and the tags ["hr"].

index = {"doc1": {"version": 1, "tags": ["hr"]}}

# Write your code below
