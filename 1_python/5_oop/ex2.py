# Lesson 5 - Ex 2: Conversation class (instance attributes, the shared-list trap)
#
#   class Conversation:
#     __init__(self, system_prompt)     store it, and give each conversation its own messages list
#     add_user(self, text)              append {"role": "user", "content": text}
#     add_assistant(self, text)         append {"role": "assistant", "content": text}
#     last_message(self)                return the last message dict, or None if there are none
#     to_api_format(self)               system message first, then all messages (list of dicts)
#     total_chars(self)                 characters across the system prompt and all messages
#     __len__(self)                     number of messages (not counting the system prompt)
#     __repr__(self)                    e.g. "Conversation(3 messages)"
#
# Then:
#   1. Create TWO conversations with different system prompts.
#   2. Add 2 user + 1 assistant message to the first, nothing to the second.
#   3. Print len() of both. The second must be 0. (If it isn't, you hit the shared-list trap.)
#   4. Print first.to_api_format() one message per line.
#   5. Print first.last_message() and second.last_message().
#   6. Print total_chars() for the first one.
#   7. In a comment, explain what would go wrong if you wrote  messages = []  at class level
#      instead of  self.messages = []  inside __init__.
#
# Hints:
#   - self.messages = [] goes inside __init__.
#   - An empty list is falsy:  if not self.messages: return None
#   - For total_chars, a generator expression inside sum() is neat.

# Write your code below

