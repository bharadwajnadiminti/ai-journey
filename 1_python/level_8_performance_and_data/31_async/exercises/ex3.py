# Topic 31 - Exercise 3: Find the blockers
#
# What to do:
#   1. The program below uses async everywhere but isn't any faster. Measure it first.
#   2. Find the three reasons, and write one sentence about each.
#   3. Repair them one at a time, and note the time after each step.
#
# Hints:
#   - Look for: a loop that waits for each call, a sleep that blocks everything, and a slow normal function.
#
# You're done when:
#   - The time falls from about 1.4 seconds to about 0.2 seconds.

import asyncio
import time


def read_file(name):
    """An old library that has no async version."""
    time.sleep(0.1)
    return f"content of {name}"


async def ask_model(text):
    time.sleep(0.1)
    return text.upper()


async def handle(name):
    text = read_file(name)
    return await ask_model(text)


async def main():
    start = time.perf_counter()
    results = []
    for name in ["a", "b", "c", "d", "e", "f", "g"]:
        results.append(await handle(name))
    print(results[0], f"{time.perf_counter() - start:.1f} s")


asyncio.run(main())

# Write your code below
