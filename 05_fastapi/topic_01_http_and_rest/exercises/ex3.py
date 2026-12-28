# Topic 1 - Exercise 3: The first version
#
# 1. POST   /articles          201; title 1 to 200 characters, body at least 20, tags at most 5 and lower case
# 2. GET    /articles          filter by tag, text search with q, limit (1 to 50, default 10)
# 3. GET    /articles/{id}     404 if it doesn't exist
# 4. PATCH  /articles/{id}     only changes the fields that were sent
# 5. DELETE /articles/{id}     204
# 6. GET    /articles/count    don't let it collide with /articles/{id}
# Unknown fields in the input are rejected. The response doesn't contain the internal field "source_path".
# Test everything with the TestClient: at least 12 tests, half of them for errors.

# Write your code below
