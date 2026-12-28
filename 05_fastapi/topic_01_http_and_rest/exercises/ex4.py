# Topic 1 - Exercise 4: One format for all errors
#
# Extend exercise 3. Every error, no matter where it comes from, looks like this:
#
#   {"error": {"code": "...", "message": "...", "fields": [...], "request_id": "req_..."}}
#
# 1. Your own errors (not_found, conflict for a title that exists already).
# 2. Validation errors (invalid_input), with a list of the fields. The rejected input must NOT appear.
# 3. HTTPExceptions of the framework, such as an unknown path or a wrong method.
# 4. Unexpected exceptions (internal_error): the client gets a general sentence, the log gets the traceback.
# 5. The request ID is also in the header X-Request-ID and in the log line.
# One test for each of the four kinds, and one that checks that a "secret" in the input isn't repeated.

# Write your code below
