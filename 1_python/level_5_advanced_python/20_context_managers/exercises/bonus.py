# Topic 20 - Bonus: Nested steps
#
# What to do:
#   1. Write a class Tracer with a context manager span(name).
#   2. Spans can be nested. At the end, report() prints them as a tree, indented, with the time of each one.
#   3. If there's an error in an inner span, it's marked with FAILED, and so are all the outer ones through which the error passes.
#   4. Show it with: request > search > embedding, and request > model.
#
# Hints:
#   - Keep the current depth in the object: up at the start, down at the end.
#   - Enter the span into the list at the START, so that the order in the report is right, and add the time later.
#
# You're done when:
#   - The time of the outer span is at least as long as the sum of the inner ones.

# Write your code below
