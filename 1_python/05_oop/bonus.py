# Lesson 5 - Bonus: EvalRunner (everything together, plus composition)
#
# Compare fake models on a small eval set, the way real teams compare real models.
#
#   @dataclass
#   class EvalCase:            question: str, expected: str
#
#   @dataclass
#   class EvalResult:          question: str, expected: str, predicted: str, correct: bool
#
#   class EvalRunner:
#       __init__(self, model, cases)     the runner HAS a model (composition) and a list of cases
#       run(self) -> list[EvalResult]    ask the model each question; correct if the
#                                        expected text appears in the prediction (case-insensitive)
#       accuracy(self, results) -> float (0.0 for an empty list)
#       report(self) -> dict             {"model": name, "accuracy": ..., "failures": [questions]}
#
# Then:
#   1. Copy (or import) BaseLLM and KeywordLLM from ex4. Make two KeywordLLM models with
#      the two answer dicts below.
#   2. Build EvalCase objects from `cases_data`.
#   3. Run an EvalRunner for each model and print each report.
#   4. Print which model won (highest accuracy). Bonus-bonus: use max(..., key=...).
#   5. Save both reports to "model_comparison.json".
#
# Hints:
#   - "paris" in prediction.lower() is a simple "contains" check.
#   - max(reports, key=lambda r: r["accuracy"])

answers_v1 = {"france": "The capital is Paris.", "japan": "The capital is Kyoto."}
answers_v2 = {"france": "Paris.", "japan": "Tokyo.", "india": "New Delhi."}

cases_data = [
    {"question": "Capital of France?", "expected": "Paris"},
    {"question": "Capital of Japan?", "expected": "Tokyo"},
    {"question": "Capital of India?", "expected": "New Delhi"},
]

# Write your code below

