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

# ---- Solution ----

import json
from pathlib import Path

SUMMARY_FILE = Path(__file__).parent / "parsed_replies.json"


def parse_reply(text: str) -> dict | None:
    """Return the reply as a dict if it's valid JSON with answer + confidence, else None."""
    # Step 1: only json.loads can fail, so only it goes inside try.
    try:
        data = json.loads(text)
    except json.JSONDecodeError:       # not JSON at all, or single quotes
        return None

    # Step 2: valid JSON could still be a list or a number, and keys could be missing.
    if isinstance(data, dict) and "answer" in data and "confidence" in data:
        return data
    return None


# Step 3: parse every reply, keeping the good ones and noting the bad ones.
parsed = []
failures = 0
for number, reply in enumerate(replies, start=1):
    result = parse_reply(reply)
    if result is None:
        failures += 1
        print(f"Reply #{number} failed: {reply}")
    else:
        parsed.append(result)

# Step 4: average confidence, guarded against an empty list.
if parsed:
    average_confidence = sum(item["confidence"] for item in parsed) / len(parsed)
else:
    average_confidence = 0.0
print(f"Average confidence: {average_confidence:.2f}")

# Step 5: save a summary. json.dump writes to a file; indent=2 keeps it readable.
summary = {
    "total": len(replies),
    "valid": len(parsed),
    "invalid": failures,
    "answers": [item["answer"] for item in parsed],
}
with open(SUMMARY_FILE, "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

# Step 6: load it back to prove the round trip worked.
with open(SUMMARY_FILE, encoding="utf-8") as f:
    loaded = json.load(f)
print(f"Valid replies read back from file: {loaded['valid']}")
