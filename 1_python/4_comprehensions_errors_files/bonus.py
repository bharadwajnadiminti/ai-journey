# Lesson 4 - Bonus: Mini eval pipeline with JSONL (everything together)
#
#   1. Write `dataset` below to "eval_data.jsonl" (one JSON object per line).
#      Then append ONE broken line, e.g. "not json at all".
#   2. Write  load_jsonl(path)  that returns (records, bad_line_count),
#      skipping blank lines and lines that aren't valid JSON.
#   3. Score each record: correct if predicted matches expected ignoring case
#      and spaces. Use comprehensions where they fit.
#   4. Build a per-category report as a dict, e.g.
#        {"geo": {"correct": 1, "total": 2, "accuracy": 0.5}, "math": {...}}
#   5. Save the full report to "eval_report.json":
#        {"overall_accuracy": ..., "by_category": {...}, "failures": [...questions...],
#         "skipped_bad_lines": ...}
#   6. Print the report nicely with json.dumps(report, indent=2).
#
# Hints:
#   - The worked example at the end of notes.md is very close to this. Try it
#     without looking first, then compare.
#   - dict.setdefault(key, {"correct": 0, "total": 0}) is handy for step 4.

dataset = [
    {"question": "Capital of France?", "category": "geo", "expected": "Paris", "predicted": " paris"},
    {"question": "Capital of Japan?", "category": "geo", "expected": "Tokyo", "predicted": "Kyoto"},
    {"question": "2 + 2?", "category": "math", "expected": "4", "predicted": "4"},
    {"question": "3 * 3?", "category": "math", "expected": "9", "predicted": "6"},
    {"question": "10 / 2?", "category": "math", "expected": "5", "predicted": "5 "},
]

# Write your code below
import json

with open("eval_data.jsonl", "w", encoding="utf-8") as f:
    for record in dataset:
        f.write(json.dumps(record) + "\n")

with open("eval_data.jsonl", "a", encoding="utf-8") as f:
    f.write("not json at all\n")


def load_jsonl(path):
    records = []
    bad_line_count = 0

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()

            if not line:
                continue

            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                bad_line_count += 1

    return records, bad_line_count


records, bad_line_count = load_jsonl("eval_data.jsonl")

for record in records:
    expected = record["expected"].strip().lower()
    predicted = record["predicted"].strip().lower()
    record["correct"] = expected == predicted


by_category = {}

for record in records:
    category = record["category"]

    stats = by_category.setdefault(
        category,
        {"correct": 0, "total": 0}
    )

    stats["total"] += 1

    if record["correct"]:
        stats["correct"] += 1


for stats in by_category.values():
    stats["accuracy"] = stats["correct"] / stats["total"]


total_correct = sum(record["correct"] for record in records)
total_records = len(records)

overall_accuracy = total_correct / total_records if total_records else 0.0

failures = [
    record["question"]
    for record in records
    if not record["correct"]
]

report = {
    "overall_accuracy": overall_accuracy,
    "by_category": by_category,
    "failures": failures,
    "skipped_bad_lines": bad_line_count
}

with open("eval_report.json", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print(json.dumps(report, indent=2))
