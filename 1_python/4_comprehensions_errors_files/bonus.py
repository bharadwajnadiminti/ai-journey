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

# ---- Solution ----

import json
from pathlib import Path

HERE = Path(__file__).parent
DATA_FILE = HERE / "eval_data.jsonl"
REPORT_FILE = HERE / "eval_report.json"


def load_jsonl(path: Path) -> tuple[list[dict], int]:
    """Load a JSONL file. Return (records, number of lines that weren't valid JSON)."""
    records = []
    bad_lines = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue                       # skip blank lines quietly
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                bad_lines += 1
    return records, bad_lines


def normalize(text: str) -> str:
    """Lower-case and strip, so ' paris' matches 'Paris'."""
    return text.strip().lower()


# Step 1: write the dataset as JSONL (one json.dumps per line), then add a broken line.
with open(DATA_FILE, "w", encoding="utf-8") as f:
    for row in dataset:
        f.write(json.dumps(row) + "\n")
with open(DATA_FILE, "a", encoding="utf-8") as f:
    f.write("not json at all\n")

# Step 2: load it back. The broken line is counted, not fatal.
records, bad_lines = load_jsonl(DATA_FILE)

# Step 3: score with a comprehension. True/False per record, in the same order.
is_correct = [normalize(r["predicted"]) == normalize(r["expected"]) for r in records]

# Step 4: per-category counts. setdefault creates the inner dict the first time.
by_category = {}
for record, correct in zip(records, is_correct):
    stats = by_category.setdefault(record["category"], {"correct": 0, "total": 0})
    stats["total"] += 1
    if correct:
        stats["correct"] += 1
for stats in by_category.values():
    stats["accuracy"] = round(stats["correct"] / stats["total"], 4)

# Step 5: overall numbers. sum() on booleans counts the Trues.
overall_accuracy = sum(is_correct) / len(records) if records else 0.0
failures = [r["question"] for r, correct in zip(records, is_correct) if not correct]

# Step 6: save and show the report.
report = {
    "overall_accuracy": round(overall_accuracy, 4),
    "by_category": by_category,
    "failures": failures,
    "skipped_bad_lines": bad_lines,
}
with open(REPORT_FILE, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print(json.dumps(report, indent=2))
