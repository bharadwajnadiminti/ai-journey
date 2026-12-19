# Lesson 2 - Ex 4: Mini eval harness (list of dicts)
#
# This is the shape of a real LLM eval: each item has a question,
# the expected answer, and what the model predicted.
#
#   1. Loop over the results.
#   2. A prediction is correct if it matches the expected answer
#      ignoring case and extra spaces ("  Paris " == "paris").
#   3. Print every FAILED item, like:
#        FAIL: What is 2 + 2? | expected: 4 | got: five
#   4. Print the accuracy as a percentage, like:  Accuracy: 60.00% (3/5)
#
# Hints:
#   - item["predicted"] reads a value from a dict.
#   - Clean both sides the same way before comparing.
#   - The ":.2%" format spec turns 0.6 into 60.00%.

results = [
    {"question": "Capital of France?", "expected": "Paris", "predicted": "  paris "},
    {"question": "What is 2 + 2?", "expected": "4", "predicted": "five"},
    {"question": "Language of this course?", "expected": "Python", "predicted": "PYTHON"},
    {"question": "Opposite of hot?", "expected": "cold", "predicted": "warm"},
    {"question": "Largest planet?", "expected": "Jupiter", "predicted": "Jupiter"},
]

# Write your code below

# FIX (readability): count correct answers UP from 0. Your version started at the
# total and subtracted failures, which works but makes the reader do mental maths.
correct = 0

for result in results:
    expected = result["expected"].strip().lower()
    predicted = result["predicted"].strip().lower()
    if predicted == expected:
        correct += 1
    else:
        print(f"FAIL: {result['question']} | expected: {result['expected']} | got: {result['predicted']}")

total = len(results)
# FIX (edge case): an empty results list would crash with ZeroDivisionError
accuracy = correct / total if total > 0 else 0.0
print(f"Accuracy: {accuracy:.2%} ({correct}/{total})")
