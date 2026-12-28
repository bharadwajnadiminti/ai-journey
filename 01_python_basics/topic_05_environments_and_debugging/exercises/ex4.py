# Topic 5 - Exercise 4: Logs that a program can read
#
# In production, nobody reads logs line by line. Programs search them. So each line becomes
# one JSON object.
#
# 1. class JsonFormatter(logging.Formatter)
#      format(record) returns one line of JSON with: time, level, name, message,
#      and everything that was passed in with extra={"fields": {...}}
# 2. answer(request_id, question)
#      - logs "request started" with request_id and the length of the question
#      - waits a random 0.01 to 0.1 seconds, which plays the model call
#      - raises a TimeoutError for about one in five requests
#      - logs "request finished" with request_id and duration_ms, or logs the error with
#        logger.exception
# 3. Send 30 requests and write the log to requests.jsonl.
# 4. Read the file again and print: how many failed, the average duration, and the slowest
#    request_id.
#
# Never write the question itself into the log, only its length. Explain why in a comment.

# Write your code below
