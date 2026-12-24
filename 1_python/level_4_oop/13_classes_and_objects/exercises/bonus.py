# Topic 13 - Bonus: A session store
#
# What to do:
#   1. Write a class SessionStore that manages one conversation per user ID. Use your Conversation from exercise 2.
#   2. get(user_id) returns the user's conversation and creates it the first time.
#   3. delete(user_id) removes it. Deleting an unknown user isn't an error.
#   4. There may be at most max_sessions conversations. If a new one is added, the one that hasn't been used for the longest time is removed.
#   5. Show that user A never sees messages of user B.
#
# Hints:
#   - A dict keeps the order in which keys were added. pop the key and add it again to move it to the end.
#   - next(iter(d)) is the oldest key.
#
# You're done when:
#   - With max_sessions=2 and the users a, b, a, c, the session of b is removed.

# Write your code below
