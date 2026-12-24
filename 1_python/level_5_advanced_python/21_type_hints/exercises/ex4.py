# Topic 21 - Exercise 4: Only what's allowed
#
# What to do:
#   1. Write make_message(role, content) in which role can only be "system", "user" or "assistant", with Literal.
#   2. mypy finds make_message("usr", "Hi"). Python doesn't. So also check it at runtime and raise a ValueError.
#   3. Don't write the allowed roles a second time for this check.
#   4. Write a type name History for a list of messages, and count_roles(history: History) -> dict[Role, int].
#
# Hints:
#   - typing.get_args(Role) returns the allowed values as a tuple.
#
# You're done when:
#   - If a fourth role is added, you change exactly one line.

# Write your code below
