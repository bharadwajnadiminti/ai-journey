# Topic 15 - Exercise 3: From inheritance to composition
#
# What to do:
#   1. The class below inherits from list. Name three list methods in a comment that cause trouble here, and why.
#   2. Rewrite it with composition: the history HAS a list.
#   3. Only allow what makes sense: add, last(n), len() and going through it with for.
#   4. Show that the limit can't be bypassed any more.
#
# Hints:
#   - With the first version, try history.extend(["x"] * 100).
#   - __len__ and __iter__ can pass the work on to the inner list.
#
# You're done when:
#   - After 100 calls of add, there are exactly 5 messages.

class History(list):
    """Keeps at most 5 messages."""

    def add(self, message):
        self.append(message)
        if len(self) > 5:
            del self[0]

# Write your code below
