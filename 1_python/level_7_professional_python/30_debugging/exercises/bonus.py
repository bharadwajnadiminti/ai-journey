# Topic 30 - Bonus: Look inside a RAG call
#
# What to do:
#   1. Write a class Trace that records for every step what went in, what came out, how long it took, and whether there was an error.
#   2. Build it in without changing the functions themselves.
#   3. report() prints it as a readable list, with long texts shortened to 60 characters.
#   4. If a step fails, it's in the report, and the error is passed on.
#   5. Save the trace as JSONL, one line per step, with the same request ID.
#
# Hints:
#   - A decorator or a context manager. Which one can see the arguments?
#
# You're done when:
#   - The report shows search, build_prompt and model in the right order.

# Write your code below
