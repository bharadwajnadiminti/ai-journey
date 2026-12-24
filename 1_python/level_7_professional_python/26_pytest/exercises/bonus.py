# Topic 26 - Bonus: First the test, then the code
#
# What to do:
#   1. Write a function truncate(messages, max_tokens) for a chat history, and write the tests BEFORE the code.
#   2. Rules: the system message always stays. After that, as many of the newest messages as possible. One token is 4 characters, rounded up. The order stays the same. If even the system message doesn't fit, there's a ValueError.
#   3. Work in small steps: one test, see it fail, write just enough code, next test.
#   4. Note after each step in a comment what you added.
#   5. At the end, check with random inputs that the limit is never exceeded.
#
# Hints:
#   - Go through the messages from the back.
#   - random.seed(0) makes the random test repeatable.
#
# You're done when:
#   - At least 7 tests, and you've seen each of them fail once.

# Write your code below
