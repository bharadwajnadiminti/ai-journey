# Topic 08 - Bonus: Load tools by name
#
# What to do:
#   1. Write a module text_tools_plugin.py with two functions, shout(text) and count(text).
#   2. In bonus.py, load the module by its name as text, not with a normal import.
#   3. Build a dict of all its functions that don't start with an underscore, and call each of them with "hello".
#   4. Explain in a comment why loading a module whose name comes from a user is dangerous.
#
# Hints:
#   - importlib.import_module("name") returns the module.
#   - vars(module).items() gives you the names and values. callable(value) tells you whether it's a function.
#
# You're done when:
#   - Adding a third function to the module makes it appear without a change in bonus.py.

# Write your code below
