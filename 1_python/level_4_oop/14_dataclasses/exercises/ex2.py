# Topic 14 - Exercise 2: Shorten a long class
#
# What to do:
#   1. Rewrite the class below as a dataclass. The behaviour must stay the same.
#   2. Compare the number of lines and write it in a comment.
#   3. Create two equal objects and show with == that they're equal.
#   4. Make sure that print doesn't show the long text, only the name and the length.
#
# Hints:
#   - field(repr=False) hides a field.
#   - A calculated value can be a @property. Properties aren't shown by the generated __repr__, so think about how the length gets in.
#
# You're done when:
#   - print shows the name and the length, but not the text.

class Prompt:
    def __init__(self, name, text, version=1, tags=None):
        self.name = name
        self.text = text
        self.version = version
        self.tags = tags if tags is not None else []

    def __eq__(self, other):
        return (self.name, self.text, self.version, self.tags) == (
            other.name, other.text, other.version, other.tags)

# Write your code below
