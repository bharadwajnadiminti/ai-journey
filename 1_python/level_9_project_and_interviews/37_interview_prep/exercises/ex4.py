# Topic 37 - Exercise 4: Flatten a nested dict
#
# What to do:
#   1. Turn nested keys into one key with dots.
#   2. Lists stay as they are. An empty dict inside stays as an empty dict.
#   3. Write the opposite as well: unflatten.
#   4. Show that unflatten(flatten(d)) == d.
#
# Hints:
#   - A function may call itself. Pass on the path so far as an argument.
#
# You're done when:
#   - All the asserts pass, also with three levels.

def flatten(data):
    ...


# assert flatten({"a": {"b": 1}}) == {"a.b": 1}
# assert flatten({"a": {"b": {"c": 2}}, "d": [1, 2]}) == {"a.b.c": 2, "d": [1, 2]}
# assert flatten({}) == {}

# Write your code below
