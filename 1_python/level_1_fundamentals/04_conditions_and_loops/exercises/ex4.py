# Topic 04 - Exercise 4: Batches for an API
#
# What to do:
#   1. An embedding API accepts at most 4 texts per call. Split the 10 texts into batches of 4.
#   2. Print for each batch: "batch 1: 4 texts, text 0 to text 3".
#   3. Count the calls and print the number at the end.
#   4. Skip empty texts BEFORE you build the batches, and print how many you skipped.
#
# Hints:
#   - range(0, len(texts), 4) gives you the start positions.
#   - Never remove elements from a list while you're looping over it. Build a new list.
#
# You're done when:
#   - 2 texts are skipped, and 8 texts become exactly 2 batches.

texts = ["t0", "", "t2", "t3", "t4", "  ", "t6", "t7", "t8", "t9"]

# Write your code below
