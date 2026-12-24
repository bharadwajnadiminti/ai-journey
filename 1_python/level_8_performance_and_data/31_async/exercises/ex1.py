# Topic 31 - Exercise 1: One after the other or at the same time (async, await, gather)
#
# Create embeddings for 12 texts. The fake model needs 0.2 seconds for each text.
#
# 1. embed(text)               async. Waits 0.2 seconds, returns [len(text), number of words].
# 2. embed_in_order(texts)     async. One after the other, with a normal for loop and await.
# 3. embed_together(texts)     async. All at the same time, with asyncio.gather.
# 4. main()                    async. Measures both and prints:
#        in order:  2.4 seconds
#        together:  0.2 seconds
#        same results: True
#
# Then:
#   1. In a copy of embed, replace asyncio.sleep with time.sleep and measure again.
#      Explain the result in a comment.
#   2. Bring back the speed WITHOUT changing the copy. Use asyncio.to_thread.
#      (The copy must be a normal function for this, not async def.)
#   3. Leave out an await on purpose. Write the warning you get in a comment, and what it means.
#
# Hints:
#   - time.perf_counter() before and after.
#   - gather takes the coroutines one by one, so unpack the list with *.
#   - asyncio.run(main()) appears only once, at the bottom.

import asyncio
import time

texts = [f"This is document number {n} about our company" for n in range(12)]

# Write your code below

