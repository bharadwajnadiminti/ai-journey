# Topic 21 - Exercise 3: One Protocol, three models
#
# What to do:
#   1. Write a Protocol Embedder with the method embed(texts: list[str]) -> list[list[float]].
#   2. Write two classes that fit it without inheriting: LengthEmbedder (length and number of words) and VowelEmbedder (number of each vowel).
#   3. Write a wrapper CachedEmbedder that takes any Embedder and fits the Protocol itself. It only passes on texts that it doesn't know yet.
#   4. Write index(texts, embedder: Embedder) -> dict[str, list[float]] and use it with all three.
#   5. Write a class with a wrong method and see what mypy says about it. Copy the message into a comment.
#
# Hints:
#   - The wrapper has to return the vectors in the order of the texts.
#
# You're done when:
#   - mypy accepts the three right ones and refuses the wrong one.

# Write your code below
