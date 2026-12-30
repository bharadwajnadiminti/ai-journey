# Topic 4 - Exercise 3: Autocomplete for a chat
#
# Write your code in place of the three dots, and keep the names.

class SearchBelow:
    """Looks through everything below the prefix each time, and takes the best ones with a heap."""

    def __init__(self):
        ...

    def add(self, question: str, times: int = 1) -> None:
        """The question was asked this many times (more)."""
        ...

    def suggest(self, prefix: str, k: int = 5) -> list[str]:
        """The k most frequent questions with this beginning. With equal frequency, alphabetically."""
        ...


class RememberTop:
    """Remembers the top 5 in each node. The same methods, and the same results for k up to 5."""

    def __init__(self):
        ...

    def add(self, question: str, times: int = 1) -> None:
        ...

    def suggest(self, prefix: str, k: int = 5) -> list[str]:
        ...
