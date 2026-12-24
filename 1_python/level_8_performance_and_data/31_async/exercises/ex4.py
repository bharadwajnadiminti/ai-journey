# Topic 31 - Exercise 4: The fastest answer wins
#
# What to do:
#   1. Ask three models at the same time and take the first answer that isn't an error.
#   2. The other calls are cancelled. Show that they really stop.
#   3. If all three fail, raise an error that contains all the messages.
#   4. Set a time limit for the whole thing.
#
# Hints:
#   - asyncio.as_completed or asyncio.wait(..., return_when=asyncio.FIRST_COMPLETED)
#   - task.cancel(), and then await the cancelled tasks with gather(..., return_exceptions=True).
#
# You're done when:
#   - "medium" wins, because "fast" fails, and "slow" never prints "slow has finished".

import asyncio


async def model(name, seconds, fails=False):
    await asyncio.sleep(seconds)
    if fails:
        raise ConnectionError(f"{name} is down")
    print(name, "has finished")
    return f"answer from {name}"


calls = [("fast", 0.05, True), ("medium", 0.1, False), ("slow", 0.5, False)]

# Write your code below
