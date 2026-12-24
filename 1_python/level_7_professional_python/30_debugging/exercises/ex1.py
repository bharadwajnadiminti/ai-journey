# Topic 30 - Exercise 1: Use the debugger
#
# What to do:
#   1. The function below returns a wrong result for the example. Find the reason with breakpoint(), without adding a single print.
#   2. Write the commands that you used and what you saw in a comment.
#   3. Repair it, and write a test that would have found the bug.
#   4. Do the same again with the debugger of VS Code, with a condition on the breakpoint.
#
# Hints:
#   - p kept and p hit show the values, n goes to the next line.
#   - How many of the hits should be left over?
#
# You're done when:
#   - You can name the line and the reason in one sentence.

def select(hits, min_score=0.7):
    """Return the texts of all hits with a score of at least min_score."""
    kept = hits
    for hit in hits:
        if hit["score"] < min_score:
            kept.remove(hit)
    return [hit["text"] for hit in kept]


hits = [
    {"text": "leave", "score": 0.9},
    {"text": "vpn", "score": 0.3},
    {"text": "lunch", "score": 0.2},
    {"text": "notice", "score": 0.8},
]
print(select(hits))      # expected: ['leave', 'notice']

# Write your code below
