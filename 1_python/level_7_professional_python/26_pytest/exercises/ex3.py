# Topic 26 - Exercise 3: A fake model that remembers
#
# What to do:
#   1. Write a class FakeModel(answers). generate(prompt) returns the prepared answers one after the other and remembers all the prompts.
#   2. If an answer is an exception, it's raised.
#   3. Write a fixture that delivers a FakeModel, and at least 5 tests for the function below.
#   4. Test: a normal answer, an empty question without a call, a repeated attempt after a timeout, giving up after 3 attempts, and that the question is in the prompt.
#   5. No test may take longer than 0.1 seconds.
#
# Hints:
#   - The function waits with a sleep that's passed in. In the test, pass in list.append and check the waiting times.
#
# You're done when:
#   - pytest -q ex3.py shows at least 5 passed in well under a second.

import time


def ask(question, model, sleep=time.sleep):
    if not question.strip():
        return "Please ask a question."
    for attempt in range(1, 4):
        try:
            return model.generate(f"Answer briefly: {question}")
        except TimeoutError:
            if attempt == 3:
                raise
            sleep(2 ** attempt)

# Write your code below
