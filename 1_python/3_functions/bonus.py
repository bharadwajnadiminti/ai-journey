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

# ---- Solution ----

# Step 1: a tiny helper so "  Paris " and "paris" compare as equal.
def normalize(text: str) -> str:
    """Lower-case the text and strip surrounding spaces."""
    return text.strip().lower()


# Step 2: score everything and return the results as a dict,
# so the caller decides how to display them.
def score_predictions(results: list[dict]) -> dict:
    """Score predictions against expected answers."""
    correct = 0
    failures = []

    for item in results:
        if normalize(item["predicted"]) == normalize(item["expected"]):
            correct += 1
        else:
            failures.append(item)

    total = len(results)
    accuracy = correct / total if total > 0 else 0.0   # no ZeroDivisionError on []

    return {"correct": correct, "total": total, "accuracy": accuracy, "failures": failures}


# Step 3: use the returned dict to print a report.
report = score_predictions(results)

print("===== Evaluation report =====")
print(f"Accuracy: {report['accuracy']:.2%} ({report['correct']}/{report['total']})")

print("\nFailures:")
if report["failures"]:
    for item in report["failures"]:
        print(f"- {item['question']} | expected: {item['expected']} | got: {item['predicted']}")
else:
    print("None")

# Step 4: the edge case. An empty list returns zeros instead of crashing.
print(f"\nEmpty input: {score_predictions([])}")
