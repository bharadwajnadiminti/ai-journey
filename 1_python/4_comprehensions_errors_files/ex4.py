# Lesson 4 - Ex 4: Parsing LLM JSON replies (JSON + exceptions)
#
# You asked a model to reply ONLY with JSON like {"answer": "...", "confidence": 0.9}.
# These are the replies you got back. Some are broken.
#
#   1. Write  parse_reply(text)  that returns a dict if:
#        - the text is valid JSON, AND
#        - it's a dict, AND
#        - it has both "answer" and "confidence" keys.
#      Otherwise return None.
#   2. Loop over replies, collect the good dicts in `parsed` and count failures.
#      For each failure print which reply number failed.
#   3. Print the average confidence of the good replies (2 decimals).
#   4. Save a summary dict to "parsed_replies.json" with indent=2:
#        {"total": ..., "valid": ..., "invalid": ..., "answers": [list of answers]}
#   5. Load the file back with json.load and print the "valid" count to prove it worked.
#
# Hints:
#   - json.loads(text) raises json.JSONDecodeError for invalid JSON.
#   - isinstance(data, dict) checks it's a dict and not, say, a list.
#   - "answer" in data checks a key exists.

replies = [
    '{"answer": "Paris", "confidence": 0.95}',
    "Sure! The answer is Paris.",
    "{'answer': 'Tokyo', 'confidence': 0.8}",
    '{"answer": "4", "confidence": 0.99}',
    '{"answer": "Jupiter"}',
    '["Paris", 0.9]',
    '{"answer": "cold", "confidence": 0.7}',
]

# Write your code below
import json


def parse_reply(text):
    try:
        data = json.loads(text)

        if isinstance(data, dict) and "answer" in data and "confidence" in data:
            return data

        return None

    except json.JSONDecodeError:
        return None


parsed = []
failures = 0

for number, reply in enumerate(replies, start=1):
    result = parse_reply(reply)

    if result is not None:
        parsed.append(result)
    else:
        failures += 1
        print(f"Reply number {number} failed.")


if parsed:
    average_confidence = sum(
        item["confidence"] for item in parsed
    ) / len(parsed)

    print(f"\nAverage confidence: {average_confidence:.2f}")
else:
    average_confidence = 0.0
    print("\nAverage confidence: 0.00")


summary = {
    "total": len(replies),
    "valid": len(parsed),
    "invalid": failures,
    "answers": [item["answer"] for item in parsed]
}

with open("parsed_replies.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print("\nSummary saved successfully.")


# 5. Load the JSON file and verify
with open("parsed_replies.json", "r", encoding="utf-8") as f:
    loaded_data = json.load(f)

print("Valid replies loaded from file:", loaded_data["valid"])
