# Topic 19 - Exercise 2: Check the arguments
#
# What to do:
#   1. Write a decorator not_empty. It raises a ValueError if one of the text arguments is empty or contains only spaces.
#   2. It checks arguments by position and by name. Other types are ignored.
#   3. The message contains the name of the function.
#   4. Use it on two functions with different arguments.
#   5. Show that __name__ and __doc__ are kept.
#
# Hints:
#   - Go through [*args, *kwargs.values()].
#   - isinstance(value, str) and not value.strip()
#
# You're done when:
#   - summarise("  ") gives an error that names "summarise", and summarise("text", max_words=0) works.

# Write your code below
