# Topic 12 - Exercise 4: Check a reply against rules
#
# What to do:
#   1. Write check(reply_text) -> list of problems. An empty list means that everything is fine.
#   2. Rules: valid JSON, an object, category is one of the allowed ones, confidence is a number between 0 and 1.
#   3. Report all the problems of a reply, not only the first one.
#   4. Go through the replies and print the problems for each, with its number.
#
# Hints:
#   - If the JSON is broken, nothing else can be checked. Return early.
#   - data.get("confidence") can be None or a text. Check the type before you compare.
#
# You're done when:
#   - Only the first reply has no problems, and nothing crashes.

ALLOWED = {"refund", "delivery", "other"}
replies = [
    '{"category": "refund", "confidence": 0.93}',
    '{"category": "Refunds", "confidence": "high"}',
    '{"category": "delivery"}',
    '["refund", 0.9]',
    '{"category": "refund", ',
]

# Write your code below
