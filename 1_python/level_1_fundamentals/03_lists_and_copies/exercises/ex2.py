# Topic 03 - Exercise 2: Keep the last messages
#
# What to do:
#   1. Build a list to_send with the system message and only the last 4 messages of the history.
#   2. The history itself must not change. Prove it by printing its length before and after.
#   3. Do it a second time with a history that has only 2 messages. Nothing may crash.
#
# Hints:
#   - history[-4:] also works if there are fewer than 4.
#   - [system] + ... creates a new list.
#
# You're done when:
#   - to_send has 5 elements the first time and 3 the second time.

system = "system: You are a helpful assistant."
history = ["user: q1", "assistant: a1", "user: q2", "assistant: a2", "user: q3", "assistant: a3"]
short_history = ["user: q1", "assistant: a1"]

# Write your code below
