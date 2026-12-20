# Lesson 4 - Ex 1: Cleaning retrieved chunks (comprehensions)
#
# Below is what a vector search might return. Use ONE comprehension per task
# (no normal for loops in this exercise).
#
#   1. texts:      a list of every chunk's text, stripped of spaces.
#   2. non_empty:  the same, but drop chunks whose text is empty after stripping.
#   3. confident:  the full chunk dicts whose score is >= 0.75.
#   4. labels:     a list with "keep" or "drop" for EVERY chunk
#                  ("keep" if score >= 0.75, else "drop").  <- if/else at the FRONT
#   5. sources:    the set of unique source file names.
#   6. score_by_id: a dict {id: score} for every chunk.
#   7. total_chars: total number of characters across all non-empty texts
#                   (hint: sum() with a generator expression).
#
# Print each result with a label.
#
# Hints:
#   - Write the normal loop in your head first, then move the append part to the front.
#   - Filtering `if` goes at the END. Choosing between two values (if/else) goes at the FRONT.
#   - Sets use {value for ...}, dicts use {key: value for ...}.

chunks = [
    {"id": "c1", "source": "hr_policy.pdf", "text": "  Employees get 24 days of leave. ", "score": 0.91},
    {"id": "c2", "source": "it_guide.pdf", "text": "   ", "score": 0.40},
    {"id": "c3", "source": "hr_policy.pdf", "text": "Notice period is 60 days.", "score": 0.78},
    {"id": "c4", "source": "finance.pdf", "text": "Reimbursements take 7 days.  ", "score": 0.66},
    {"id": "c5", "source": "it_guide.pdf", "text": "Use the VPN when remote.", "score": 0.83},
]

# Write your code below
texts = [chunk['text'].strip() for chunk in chunks]
print(texts)

non_empty = [chunk['text'].strip() for chunk in chunks if chunk['text'].strip()]
print(non_empty)

confident = [chunk for chunk in chunks if chunk["score"] >= 0.75]
print(confident)

labels = ["keep" if chunk["score"] >= 0.75 else "drop" for chunk in chunks]
print(labels)

sources = {chunk['source'] for chunk in chunks}
print(sources)

score_by_id = {chunk['id']:chunk['score'] for chunk in chunks}
print(score_by_id)


total_chars = sum(
    len(chunk["text"].strip())
    for chunk in chunks
    if chunk["text"].strip()
)
print(total_chars)