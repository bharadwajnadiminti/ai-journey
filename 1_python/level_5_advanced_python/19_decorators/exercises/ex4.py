# Topic 19 - Exercise 4: Your own mini framework
#
# What to do:
#   1. Write a class App with a dict of routes and two decorators as methods: get(path) and post(path).
#   2. app.handle("GET", "/health") finds the right function and returns its result.
#   3. An unknown address returns {"error": "not found"}, and a wrong method for a known path returns {"error": "method not allowed"}.
#   4. The decorator returns the function unchanged, so that it can still be called normally.
#   5. app.handle("POST", "/chat", question="What is RAG?") passes the named arguments on.
#
# Hints:
#   - Use (method, path) as the key.
#   - get(path) returns a decorator. That's the same shape as retry(times).
#
# You're done when:
#   - All five points are shown with one example each. You've now built the basic idea of FastAPI.

# Write your code below
