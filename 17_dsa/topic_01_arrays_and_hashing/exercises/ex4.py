# Topic 1 - Exercise 4: Find duplicates in a document collection
#
# 1. Create 20,000 texts, of which 2,000 are copies, 1,000 of them with different upper/lower case and spaces.
# 2. normalize(text) and exact_groups(texts): groups of indexes with the same content, in O(total length), via a hash of the normalised text.
# 3. shingles(text, k=3): set of all sequences of three words. jaccard(a, b): size of the intersection divided by the union.
# 4. near_duplicates(texts, threshold): pairs with a similarity of at least 0.8, WITHOUT comparing all the pairs. Use a dictionary from shingle to the documents that contain it.
# 5. Count how many comparisons this saves compared with all the pairs.
# 6. report.md: time and number of comparisons, and one case in which your method is slow.
#
# Write your code in place of the three dots, and keep the names.

def normalize(text: str) -> str:
    """Lower case, and exactly one space between the words."""
    ...


def exact_groups(texts: list[str]) -> list[list[int]]:
    """Groups of positions with the same content after normalizing. Only groups with at least two."""
    ...


def shingles(text: str, k: int = 3) -> set[str]:
    """All sequences of k words, joined with one space. "a b c d" gives {"a b c", "b c d"}."""
    ...


def jaccard(a: set[str], b: set[str]) -> float:
    """What both have in common, divided by everything together. 0.0 if both are empty."""
    ...


def near_duplicates(texts: list[str], threshold: float = 0.8) -> set[tuple[int, int]]:
    """Pairs of positions (smaller one first) with at least this similarity."""
    ...
