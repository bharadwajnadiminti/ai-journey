# Topic 20 - Exercise 4: Suppress, but not everything
#
# What to do:
#   1. Write your own version of contextlib.suppress as a class: Ignore(*error_types).
#   2. It counts how many errors were ignored: ignore.count
#   3. Errors of other types are passed on.
#   4. Go through the list below and add up the numbers that can be converted. Use one Ignore object for the whole loop.
#
# Hints:
#   - __exit__ gets the type of the error as its first argument. It's None if there was no error.
#   - Return True only if issubclass(error_type, self.error_types).
#
# You're done when:
#   - The sum is 60, and count is 2.

values = ["10", "twenty", "20", None, "30"]

# Write your code below
