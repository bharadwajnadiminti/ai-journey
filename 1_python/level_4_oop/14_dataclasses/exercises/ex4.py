# Topic 14 - Exercise 4: Nested data from JSON
#
# What to do:
#   1. Write dataclasses TestCase(question, expected) and Dataset(name, cases).
#   2. Write a function dataset_from_dict(data) that also turns the inner dicts into TestCase objects.
#   3. TestCase raises a ValueError if the question is empty.
#   4. Load the data below. Print the type of the first case.
#   5. Convert the dataset back to a dict and compare it with the original.
#
# Hints:
#   - Dataset(**data) alone leaves the inner values as dicts.
#   - asdict also converts the objects inside.
#
# You're done when:
#   - The type is TestCase, and the comparison prints True.

data = {
    "name": "hr_questions",
    "cases": [
        {"question": "How many days of leave?", "expected": "24"},
        {"question": "Notice period?", "expected": "60 days"},
    ],
}

# Write your code below
