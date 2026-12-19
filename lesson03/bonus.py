# Lesson 3 - Bonus: Eval harness as functions (L2 Ex 4, refactored)
#
# Write two functions:
#
#   normalize(text) -> str
#       lower-case and strip the text.
#
#   score_predictions(results) -> dict
#       Returns a dict like:
#       {"correct": 3, "total": 5, "accuracy": 0.6, "failures": [<failed items>]}
#       Use normalize() for the comparison.
#
# Then print a short report from the returned dict (accuracy as a %, and
# each failure on its own line).
#
# Edge case: what should score_predictions([]) return? Make sure it doesn't
# crash with ZeroDivisionError.

results = [
    {"question": "Capital of France?", "expected": "Paris", "predicted": "  paris "},
    {"question": "What is 2 + 2?", "expected": "4", "predicted": "five"},
    {"question": "Language of this course?", "expected": "Python", "predicted": "PYTHON"},
    {"question": "Opposite of hot?", "expected": "cold", "predicted": "warm"},
    {"question": "Largest planet?", "expected": "Jupiter", "predicted": "Jupiter"},
]

# Write your code below

