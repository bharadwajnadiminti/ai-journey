# Topic 4 - Exercise 3: Autocomplete for a chat
#
# 1. trie.py: insert, search, starts_with, delete (remove nodes that nobody needs any more), and len(trie) for the number of nodes.
# 2. suggest(prefix, k=5): the most frequent questions with this beginning. Test data: 50,000 questions with frequencies, made with a program.
# 3. Two versions: search below the prefix each time and take the top k with a heap; or remember the top 5 in each node. Measure time and memory (tracemalloc).
# 4. When a question is asked again, the frequency rises. Which version makes this easier? Answer as a comment.
# 5. tokenizer.py: longest match: from a vocabulary of 2,000 parts, cut up a text by always taking the longest matching part. With the trie.
# 6. Compare both with a simple version over all the questions: the same results for 200 prefixes.
#
# Write your code in place of the three dots, and keep the names.

class Trie:
    """A tree of letters."""

    def __init__(self):
        ...

    def insert(self, word: str) -> None:
        ...

    def search(self, word: str) -> bool:
        """Was exactly this word inserted?"""
        ...

    def starts_with(self, prefix: str) -> bool:
        """Is there a word with this beginning?"""
        ...

    def delete(self, word: str) -> bool:
        """Removes a word and all the nodes that nobody needs any more. False if it wasn't there."""
        ...

    def __len__(self) -> int:
        """The number of nodes without the root. This way, you see whether delete tidies up."""
        ...
