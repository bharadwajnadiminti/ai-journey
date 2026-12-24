# Topic 31 - Exercise 2: Many model calls, but in a controlled way (Semaphore, timeout, retry)
#
# unreliable_model below behaves like a real service: sometimes it's busy, and one question
# never gets an answer. You process all 20 questions without a single one being lost.
#
# 1. ask_safely(limit, question) -> dict
#      - at most 5 calls at the same time, with a semaphore
#      - a time limit of 0.5 seconds for each attempt
#      - up to 3 attempts for ConnectionError. A timeout is NOT tried again.
#      - between the attempts, wait 0.05 and then 0.1 seconds
#      - always returns {"question": ..., "answer": ... or None, "error": ... or None,
#        "attempts": ...}. It never raises an error.
#
# 2. main()
#      Sends all the questions and prints:
#         20 questions: 19 answered, 1 failed
#         attempts in total: 27
#         most calls at the same time: 5
#      and below it, each failed question with the reason.
#
# Then:
#   1. Change the limit to 1 and to 20, and measure the time each time. Write the three
#      times in a comment.
#   2. Should the waiting time between attempts be inside or outside of "async with limit"?
#      What's the difference? (comment)
#
# Hints:
#   - busiest is counted by the fake model itself. You only have to print it.
#   - Reset calls and busiest before you measure again.
#   - async with asyncio.timeout(0.5): raises a TimeoutError.

import asyncio
import time

calls = {}
running = 0
busiest = 0


async def unreliable_model(question):
    global running, busiest
    running += 1
    busiest = max(busiest, running)
    try:
        calls[question] = calls.get(question, 0) + 1
        number = int(question.split()[-1])
        if number == 13:
            await asyncio.sleep(60)
        await asyncio.sleep(0.05)
        if number % 3 == 0 and calls[question] == 1:
            raise ConnectionError("model busy")
        return f"answer {number}"
    finally:
        running -= 1


questions = [f"question {n}" for n in range(20)]

# Write your code below

