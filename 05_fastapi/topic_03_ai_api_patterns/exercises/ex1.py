# Topic 3 - Exercise 1: Measure what blocks
#
# 1. Five endpoints that each "ask a model" for 0.3 seconds:
#      a) async def with time.sleep       b) async def with asyncio.sleep
#      c) def with time.sleep             d) async def with run_in_threadpool(time.sleep, 0.3)
#      e) async def with a calculation in pure Python that takes about 0.3 seconds
# 2. Send 1, 10, 50 and 100 requests at the same time, and measure the total time.
# 3. While 50 requests run on each of them, measure how long GET /health takes.
# 4. Print both as a table, and explain every number in a comment.

# Write your code below
