# Topic 5 - Bonus: Queens, words and an unknown alphabet
#
# Write your code in place of the three dots, and keep the names.

class MiniHNSW:
    """A graph of vectors in which each one is connected with its nearest ones. Only one level."""

    def __init__(self, links: int = 8, width: int = 40):
        """links: how many neighbours a new vector gets. width: how thoroughly it looks for them."""
        ...

    def insert(self, vector: list[float]) -> None:
        ...

    def search(self, query: list[float], k: int = 10, width: int = 50) -> list[int]:
        """The numbers of the k nearest vectors, the nearest first. The first inserted vector has the number 0."""
        ...
