# Topic 2 - Exercise 4: Tests with a fake model
#
# POST /ask {question, conversation_id?}
#   - loads the last 6 messages, builds the prompt, calls llm.generate, stores question and answer
#   - 503 with Retry-After if the model isn't available; 502 for an empty answer
#
# FakeLLM remembers its prompts and can answer, raise an exception, or answer differently in turn.
#
# Tests:
# 1. The prompt contains the system rules, the history in the right order, and the question at the end.
# 2. Only the last 6 messages are included, even if there are 20.
# 3. Invalid input never reaches the model.
# 4. If the model fails, the question is stored with status "failed", but no answer.
# 5. Another user's conversation: 404, and the model isn't called.
# 6. Break the code on purpose in three places, and write down which test noticed it.

# Write your code below
