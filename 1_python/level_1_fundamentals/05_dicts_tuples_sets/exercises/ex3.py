# Topic 05 - Exercise 3: Read a nested API answer
#
# What to do:
#   1. Print the text of the first choice, the total number of tokens and the finish reason.
#   2. Do the same for answer_2, in which parts are missing. Use "" and 0 as defaults.
#   3. No KeyError and no IndexError may occur.
#
# Hints:
#   - .get("usage", {}).get("total", 0) reads two levels safely.
#   - choices can be an empty list. Check that before you use [0].
#
# You're done when:
#   - Both answers are printed with the same code, for example in a loop over both.

answer_1 = {
    "choices": [{"text": "RAG adds documents to the prompt.", "finish_reason": "stop"}],
    "usage": {"input": 120, "output": 9, "total": 129},
}
answer_2 = {"choices": []}

# Write your code below
