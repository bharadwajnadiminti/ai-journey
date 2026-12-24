# Topic 07 - Bonus: A chain of steps
#
# What to do:
#   1. Write make_pipeline(*steps). It returns a function that sends a text through all the steps in order.
#   2. Build a pipeline from str.strip, str.lower and your own function that shortens a text to 20 characters.
#   3. Create a second pipeline with one additional step, without changing the first one.
#   4. Create the prefix steps for "Q: " and "A: " in a loop, and show that each keeps its own prefix.
#
# Hints:
#   - Inside, a for loop is enough: text = step(text).
#   - Watch out for late binding in part 4.
#
# You're done when:
#   - The first pipeline turns "  What Is RETRIEVAL Augmented Generation?  " into "what is retrieval au".

# Write your code below
