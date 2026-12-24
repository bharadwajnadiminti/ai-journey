# Topic 17 - Bonus: Tools that register themselves
#
# What to do:
#   1. Write a base class Tool with a dict registry as a class attribute.
#   2. Every subclass is entered into it automatically under its attribute name, as soon as it's defined.
#   3. Write the class method Tool.create(name), which returns an object of the right class. Unknown names give a helpful error.
#   4. Write two tools with a method run(text) and use them only through Tool.create.
#   5. A second tool with the same name raises a ValueError when it's defined.
#
# Hints:
#   - __init_subclass__(cls, **kwargs) is called for each new subclass. Don't forget super().__init_subclass__(**kwargs).
#
# You're done when:
#   - Adding a third tool needs no change in Tool.

# Write your code below
