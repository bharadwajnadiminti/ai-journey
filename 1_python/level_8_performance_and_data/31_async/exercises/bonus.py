# Topic 31 - Bonus: Producer and consumer
#
# What to do:
#   1. One task reads documents (one every 0.01 s) and puts them into a queue. Three workers take them out and "embed" them (0.05 s each).
#   2. The queue holds at most 5 documents, so that the memory doesn't fill up. Show that the producer has to wait.
#   3. At the end, all the workers stop properly, and no document is lost.
#   4. If embedding a document fails, it's tried a second time, and then written to a list of failures.
#   5. Print every 10 documents how many are done and how full the queue is.
#
# Hints:
#   - asyncio.Queue(maxsize=5), queue.join() and queue.task_done()
#   - One None per worker can be the signal to stop.
#
# You're done when:
#   - With 40 documents, the sum of done and failed is exactly 40.

# Write your code below
