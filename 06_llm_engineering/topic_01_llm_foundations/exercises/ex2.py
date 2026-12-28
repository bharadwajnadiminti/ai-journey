# Topic 1 - Exercise 2: One interface, three models
#
# 1. Reply (frozen dataclass): text, model, input_tokens, output_tokens, complete, duration_ms
# 2. An interface LLM with generate(messages, system, max_tokens)
# 3. Three implementations: one real provider (or Ollama on your computer), FakeLLM with a list of
#    answers, and LoggingLLM, which wraps another one and writes one JSON line per call
#    (purpose, model, tokens, duration, complete; NOT the content)
# 4. A chat in the terminal with history. /cost shows the tokens so far, /new begins a new conversation.
# 5. If an answer was cut off, the user sees this.
# Test 1 to 4 with FakeLLM: at least 8 tests, without any network.

# Write your code below
