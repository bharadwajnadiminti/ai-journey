# Topic 26 - Exercise 1, part 1: the code under test
#
# This module contains THREE bugs. Don't look for them by reading. Write tests in
# test_ex1.py that find them, and only then fix them here.


def normalise(text):
    """Lower case, no spaces at the ends, only single spaces inside."""
    return text.strip().lower().replace("  ", " ")


def chunk_words(text, size, overlap=0):
    """Cut a text into chunks of `size` words. Neighbours share `overlap` words.

    chunk_words("a b c d e", size=3, overlap=1) -> ["a b c", "c d e"]
    Raises ValueError if size isn't positive, or if overlap isn't smaller than size.
    """
    if size <= 0:
        raise ValueError("size must be positive")
    if overlap > size:
        raise ValueError("overlap must be smaller than size")
    words = text.split()
    chunks = []
    for start in range(0, len(words), size - overlap):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
    return chunks


def accuracy(predictions, expected):
    """Share of right predictions, ignoring upper and lower case. 0.0 for empty lists."""
    right = sum(p.lower() == e.lower() for p, e in zip(predictions, expected))
    return right / len(predictions)
