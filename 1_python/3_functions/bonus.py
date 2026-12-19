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

def normalize(text):
    return text.lower().strip()


def score_predictions(results):
    correct = 0
    total = len(results)
    failures = []

    for item in results:
        expected = normalize(item["expected"])
        predicted = normalize(item["predicted"])

        if expected == predicted:
            correct += 1
        else:
            failures.append(item)

    # Handle empty results safely
    accuracy = correct / total if total > 0 else 0.0

    return {
        "correct": correct,
        "total": total,
        "accuracy": accuracy,
        "failures": failures
    }

# Score predictions
report = score_predictions(results)

# Print evaluation report
print("===== EVALUATION REPORT =====")
print(f"Correct: {report['correct']}/{report['total']}")
print(f"Accuracy: {report['accuracy'] * 100:.2f}%")

print("\nFailures:")

if report["failures"]:
    for failure in report["failures"]:
        print(f"Question: {failure['question']}")
        print(f"Expected: {failure['expected']}")
        print(f"Predicted: {failure['predicted']}")
        print("-" * 30)
else:
    print("No failures!")

# Test empty list
print("\nEmpty results:", score_predictions([]))
