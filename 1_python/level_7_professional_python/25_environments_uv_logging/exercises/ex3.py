# Topic 25 - Exercise 3: Never show the secret
#
# What to do:
#   1. Write a class Secret(value). print and repr show only "Secret(***)".
#   2. reveal() returns the real value. That's the only way to it.
#   3. Write a logging.Filter that replaces the secret with *** if it appears in a log message anyway.
#   4. Show three cases: print, an f-string, and a log message with the real key in it.
#
# Hints:
#   - __repr__ is also used when the object is inside a list or a dict.
#   - A filter can change record.msg and record.args. record.getMessage() gives the complete text.
#
# You're done when:
#   - The text "sk-test-4711" doesn't appear anywhere in the output.

KEY = "sk-test-4711"

# Write your code below
