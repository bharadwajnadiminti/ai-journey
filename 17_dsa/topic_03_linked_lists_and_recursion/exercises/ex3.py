# Topic 3 - Exercise 3: Recursion over nested data
#
# 1. flatten(data): {"a": {"b": [1, 2]}} becomes {"a.b.0": 1, "a.b.1": 2}.
# 2. unflatten(flat): the way back. unflatten(flatten(x)) == x for 200 random structures without empty containers.
# 3. redact(data, names): replaces values of secret keys (password, token...) at any depth, without changing the original.
# 4. diff(old, new): list of (path, old value, new value), also for added and missing ones.
# 5. Each one with a depth limit of 100 and a clear error above that.
# 6. Write flatten again without recursion, with your own stack, and test it with a depth of 50,000.

# Write your code below
