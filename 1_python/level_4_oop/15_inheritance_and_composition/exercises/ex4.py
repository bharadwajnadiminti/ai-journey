# Topic 15 - Exercise 4: Layers around a model
#
# What to do:
#   1. Write WithRetry(model, attempts) and WithLimit(model, max_calls). Both have generate(prompt).
#   2. WithRetry repeats after a ConnectionError. WithLimit raises a RuntimeError after max_calls calls.
#   3. Combine both around FlakyModel, once in each order.
#   4. Explain in a comment why the order matters for the number of calls that are counted.
#
# Hints:
#   - Neither of the classes inherits from anything. They keep the model in self.model.
#
# You're done when:
#   - In one order, a retry counts towards the limit, and in the other one it doesn't.

class FlakyModel:
    """Fails on every first attempt."""

    def __init__(self):
        self.attempts = 0

    def generate(self, prompt):
        self.attempts += 1
        if self.attempts % 2 == 1:
            raise ConnectionError("try again")
        return f"answer to {prompt}"

# Write your code below
