# Topic 3 - Exercise 3: Jobs that survive
#
# 1. POST /documents -> 202 with a job_id; GET /jobs/{id} -> status, step, progress, attempts, error
# 2. A worker with a queue in Redis (fakeredis): read, cut, embed (all of them fakes).
# 3. TemporaryError: again, with a growing, random pause, at most 4 attempts.
#    PermanentError: failed at once, with a reason that a user understands.
# 4. Jobs that are lying in "processing" for longer than their time limit go back into the queue.
# 5. Processing is idempotent: running the same job twice leaves the same number of chunks.
# Tests: success, success at the third attempt, damaged file, a worker that dies in the middle, a job that
# runs twice. Pass the time in as a function, so that nobody has to wait.

# Write your code below
