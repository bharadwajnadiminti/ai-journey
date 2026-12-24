# Topic 18 - Bonus: Peek
#
# What to do:
#   1. Write a class Peekable that wraps any iterator.
#   2. peek() shows the next element without using it up. Called several times, it always shows the same one.
#   3. It still works in a for loop and with next().
#   4. At the end, peek(default) returns the default.
#   5. Use it to group numbers that follow each other: [1, 2, 3, 7, 8, 12] becomes [1, 2, 3], [7, 8], [12].
#
# Hints:
#   - Keep the element that has already been fetched in an attribute, and use a special object for "nothing there".
#   - None can be a real element. Use _EMPTY = object() instead.
#
# You're done when:
#   - It also works with an iterator that contains None.

# Write your code below
