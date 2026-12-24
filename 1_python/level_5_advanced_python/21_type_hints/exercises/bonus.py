# Topic 21 - Bonus: A checker at runtime
#
# What to do:
#   1. Write a decorator checked that checks the arguments of a function against its type hints when it's called.
#   2. It supports str, int, float, bool, X | None, and list[...] of these.
#   3. A wrong type raises a TypeError with the name of the argument, the expected type and the type received.
#   4. Unknown hints are skipped, not reported.
#   5. Explain in a comment why you'd use Pydantic for this in a real project.
#
# Hints:
#   - inspect.signature(function).bind(*args, **kwargs).arguments gives you names and values.
#   - typing.get_origin and typing.get_args take a hint apart. For X | None, get_origin is types.UnionType.
#
# You're done when:
#   - search(query=5) and search("x", limit="3") give a clear error, and search("x", limit=None) works.

# Write your code below
