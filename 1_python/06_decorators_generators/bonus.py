# Lesson 6 - Bonus: A caching, rate-limited, streaming fake model (everything together)
#
# 1. A decorator cache_to_file(path)
#      Stores results in a JSON file, so that they survive a restart of the program.
#      Key: the prompt. If the prompt is already in the file, the function isn't called.
#
# 2. A decorator rate_limit(calls, seconds)
#      Allows at most `calls` calls in any period of `seconds`. If there are too many,
#      it WAITS (time.sleep) until the next one is allowed.
#
# 3. A generator stream(text)
#      Yields the text word by word.
#
# 4. A context manager collect_stats()
#      Gives a dict to the with block, and prints it at the end:
#      number of real model calls, number of cache hits, total time.
#
# Then:
#   1. Put both decorators on ask_model. Think about the order: a cache hit shouldn't count
#      towards the rate limit. Write in a comment why your order is right.
#   2. Ask the five questions below inside collect_stats() and stream each answer.
#      There must be 3 real calls and 2 cache hits.
#   3. Run the program a second time without deleting the file. Now there must be 0 real calls.
#   4. Use rate_limit(calls=2, seconds=1) and show that the third real call had to wait.
#
# Hints:
#   - For the rate limit, keep a list of the times of the last calls. Remove the ones that are
#     older than `seconds`. If there are still `calls` left, sleep until the oldest one expires.
#   - time.monotonic() is the right clock for measuring periods.
#   - Count hits and calls in a dict that the decorators and collect_stats can both reach.

questions = [
    "What is RAG?",
    "What is LoRA?",
    "What is RAG?",
    "What is MCP?",
    "What is LoRA?",
]

# Write your code below

