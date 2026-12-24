# Topic 14 - Bonus: Your own small dataclass
#
# What to do:
#   1. Write a function describe(cls) that returns the fields of any dataclass as text, for example "model: str, temperature: float = 0.2".
#   2. Write load(cls, data), which creates an object from a dict, ignores unknown keys, and names all the missing ones in one ValueError.
#   3. Test both with two different dataclasses.
#
# Hints:
#   - dataclasses.fields(cls) gives you name, type and default of each field.
#   - A field without a default has the value dataclasses.MISSING.
#
# You're done when:
#   - load works for both classes without knowing them.

# Write your code below
