# Topic 37 - Exercise 3: Trim a chat history
#
# What to do:
#   1. Return the history so that it fits within max_tokens. The system message always stays, and then as many of the newest messages as possible.
#   2. One token is 4 characters, rounded up per message.
#   3. The order stays the same, and the input isn't changed.
#   4. What should happen if even the system message is too long? Decide, and write it into the docstring.
#
# Hints:
#   - Go through the messages from the back, and stop at the first one that doesn't fit.
#
# You're done when:
#   - With 7 tokens, the system message and the last two messages are left.

def trim(messages, max_tokens):
    ...


messages = [
    {"role": "system", "content": "Be brief."},         # 3 tokens
    {"role": "user", "content": "x" * 40},              # 10 tokens
    {"role": "assistant", "content": "Hello!"},         # 2 tokens
    {"role": "user", "content": "Thanks"},              # 2 tokens
]

# Write your code below
