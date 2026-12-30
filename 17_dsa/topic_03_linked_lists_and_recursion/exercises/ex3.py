# Topic 3 - Exercise 3: Recursion over nested data
#
# 1. flatten(data): {"a": {"b": [1, 2]}} becomes {"a.b.0": 1, "a.b.1": 2}.
# 2. unflatten(flat): the way back. unflatten(flatten(x)) == x for 200 random structures without empty containers.
# 3. redact(data, names): replaces values of secret keys (password, token...) at any depth, without changing the original.
# 4. diff(old, new): list of (path, old value, new value), also for added and missing ones.
# 5. Each one with a depth limit of 100 and a clear error above that.
# 6. Write flatten again without recursion, with your own stack, and test it with a depth of 50,000.
#
# Write your code in place of the three dots, and keep the names.

def flatten(data) -> dict:
    """{"a": {"b": [1, 2]}} becomes {"a.b.0": 1, "a.b.1": 2}. ValueError if it's nested more than 100 levels deep."""
    ...


def unflatten(flat: dict):
    """The way back."""
    ...


def redact(data, names: set[str]):
    """A copy in which the values of these keys are "***", at any depth. The original stays as it is."""
    ...


def diff(old, new) -> list[tuple]:
    """(path, old value, new value) for each difference. What's missing on one side is None there."""
    ...


def flatten_loop(data) -> dict:
    """Like flatten, but without recursion and without a depth limit."""
    ...
