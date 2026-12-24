# Topic 27 - Exercise 2: The body of a chat request
#
# What to do:
#   1. Write a model ChatRequest: question (1 to 500 characters, without spaces at the ends), history (list of messages, at most 20), temperature (0 to 1, default 0.2).
#   2. A message has a role ("user" or "assistant") and a content that isn't empty.
#   3. Unknown fields aren't allowed.
#   4. If there's a history, the last message in it must be from the assistant.
#   5. Check the four requests and print one readable line per problem.
#
# Hints:
#   - Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
#   - The rule in part 4 compares nothing outside the history, so a field_validator is enough.
#
# You're done when:
#   - The first request is valid, and the others report 1, 1 and 2 problems.

requests = [
    {"question": "  How much leave do I get? "},
    {"question": "   "},
    {"question": "And in Berlin?", "history": [{"role": "user", "content": "Hi"}]},
    {"question": "Hi", "temperature": 3, "top_k": 5},
]

# Write your code below
