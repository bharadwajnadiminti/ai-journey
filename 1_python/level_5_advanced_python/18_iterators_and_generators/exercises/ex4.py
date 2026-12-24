# Topic 18 - Exercise 4: Watching a stream
#
# What to do:
#   1. fake_stream delivers an answer in small pieces, as a model does.
#   2. Write a generator with_stats(stream) that passes on every piece unchanged, and at the end prints how many pieces there were and how long the first one took.
#   3. Write a generator until_stop(stream, stop) that ends as soon as the text so far contains the stop word. The stop word itself isn't passed on.
#   4. Print the answer while it arrives: print(piece, end="", flush=True).
#   5. Use both together.
#
# Hints:
#   - time.perf_counter() before the loop and at the first piece.
#   - In this exercise, the stop word always arrives as one complete piece. Write in a comment what would be harder if it were cut into two pieces.
#
# You're done when:
#   - The output ends before "END", and the statistics are printed.

import time


def fake_stream():
    for piece in ["RAG ", "adds ", "documents ", "to ", "the ", "prompt. ", "END", " not shown"]:
        time.sleep(0.03)
        yield piece

# Write your code below
