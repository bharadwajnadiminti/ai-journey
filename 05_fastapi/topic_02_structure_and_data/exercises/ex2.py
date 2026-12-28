# Topic 2 - Exercise 2: With a database
#
# 1. Tables conversations and messages (role, content, created_at) with SQLAlchemy.
# 2. POST /conversations, GET /conversations/{id}, POST /conversations/{id}/messages,
#    DELETE /conversations/{id} (with its messages)
# 3. One single function loads a conversation of the logged-in user. All endpoints use it.
# 4. A test for every endpoint in which a second user tries to get in: always 404.
# 5. If storing the second of two messages fails, the first mustn't be stored either. Test it.
# SQLite in memory is enough. Write down in a comment what you couldn't test with it.

# Write your code below
