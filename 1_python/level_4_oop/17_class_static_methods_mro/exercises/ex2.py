# Topic 17 - Exercise 2: Mixins and the MRO
#
# What to do:
#   1. Write TimingMixin and RetryMixin for a class with generate(prompt). Each one calls super().generate(prompt).
#   2. Combine them: class A(TimingMixin, RetryMixin, SlowModel) and class B(RetryMixin, TimingMixin, SlowModel).
#   3. Print the names in the MRO of both classes.
#   4. Call both, and explain in a comment what changes in the measured time.
#
# Hints:
#   - [c.__name__ for c in A.__mro__]
#   - Which of the two is outside, and what does it measure as a result?
#
# You're done when:
#   - For A there's one measured time that includes the failed attempt. For B, every attempt is measured separately.

import time


class SlowModel:
    """Fails the first time and works the second time."""

    def __init__(self):
        self.calls = 0

    def generate(self, prompt):
        self.calls += 1
        time.sleep(0.05)
        if self.calls == 1:
            raise ConnectionError("overloaded")
        return f"answer to {prompt}"

# Write your code below
