# Topic 3 - Bonus: The remaining lists
#
# Write your code in place of the three dots, and keep the names.

class RandomNode:
    """A node that additionally points to any node of its list, or to None."""

    def __init__(self, value):
        self.value, self.next, self.random = value, None, None


def copy_random(head: RandomNode | None) -> RandomNode | None:
    """An independent copy of the whole list. No pointer of it leads into the original."""
    ...
