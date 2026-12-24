# Topic 16 - Exercise 1: A dataset that behaves like a list
#
# What to do:
#   1. Write a class ChunkCollection that's created from a list of texts.
#   2. Make these work: len(c), c[0], c[-1], c[1:3], "text" in c and a for loop.
#   3. A slice returns a ChunkCollection again and not a list.
#   4. __repr__ shows the number and the first 20 characters of the first text.
#
# Hints:
#   - With a slice, __getitem__ receives a slice object. isinstance(position, slice) tells you.
#
# You're done when:
#   - type(c[1:3]).__name__ is ChunkCollection.

texts = ["RAG adds documents", "LoRA trains few weights", "MCP connects tools", "Agents use tools"]

# Write your code below
