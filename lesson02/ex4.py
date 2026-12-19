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

counter = len(results)

for result in results:
    if result['expected'].strip().lower() != result['predicted'].strip().lower():
        counter -= 1
        print(f"FAIL: {result['question']} | expected: {result['expected']} | got: {result['predicted']}")

print(f"Accuracy: {counter/len(results):.2%} ({counter}/{len(results)})")