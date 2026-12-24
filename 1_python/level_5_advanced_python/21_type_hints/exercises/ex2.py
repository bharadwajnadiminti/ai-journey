# Topic 21 - Exercise 2: Add the hints
#
# What to do:
#   1. Add type hints to all the functions below, for the arguments and the return value.
#   2. Don't change the code itself.
#   3. Run mypy --strict ex2.py until it reports no errors.
#   4. One function has a real bug that the hints bring to light. Describe it in a comment and repair it.
#
# Hints:
#   - pip install mypy
#   - What does find return if nothing fits?
#
# You're done when:
#   - mypy reports: Success: no issues found

def average(scores):
    if not scores:
        return None
    return sum(scores) / len(scores)


def find(documents, name):
    for document in documents:
        if document["name"] == name:
            return document


def title_of(documents, name):
    return find(documents, name)["title"].upper()


def keep_if(texts, condition):
    return [text for text in texts if condition(text)]

# Write your code below
