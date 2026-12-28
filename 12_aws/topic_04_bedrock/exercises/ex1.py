# Topic 4 - Exercise 1: One client for several models
#
# 1. ask(messages, model, tools=None, schema=None, stream=False) with the Converse API.
# 2. A result with text, tool calls, stop reason, tokens, duration and costs in cents.
# 3. Errors: throttled (repeat with pauses), access denied (clear message), input too long (shorten or refuse),
#    timeout. Each one as its own exception.
# 4. The same 20 questions to 3 models: quality (you judge), duration, costs. Table in ex1.md.
# 5. Structured output for one of the tasks, checked with Pydantic.
# 6. Tests with a stand-in for the client, including the stream.

# Write your code below
