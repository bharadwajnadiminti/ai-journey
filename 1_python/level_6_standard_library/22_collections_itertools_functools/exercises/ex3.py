# Topic 22 - Exercise 3: The last messages of every chat
#
# What to do:
#   1. Each message belongs to a chat. Keep only the last 3 messages per chat.
#   2. Use a defaultdict in which every value is a deque with maxlen=3.
#   3. Count with a Counter how many messages each chat had in total.
#   4. Print for each chat: "a: 5 messages, last: m5, m7, m8".
#
# Hints:
#   - defaultdict needs a function without arguments: lambda: deque(maxlen=3)
#
# You're done when:
#   - Chat b shows 2 messages, chat a shows 5.

messages = [
    ("a", "m1"), ("b", "m2"), ("a", "m3"), ("c", "m4"),
    ("a", "m5"), ("b", "m6"), ("a", "m7"), ("a", "m8"),
]

# Write your code below
