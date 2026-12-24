# Exercises for Topic 31: async and await

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | One after the other or at the same time | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Many calls, but in a controlled way | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Find the blockers | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | The fastest answer wins | [`ex4.py`](ex4.py) | to do |
| Bonus | Producer and consumer | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: One after the other or at the same time

**File:** [`ex1.py`](ex1.py)

Call a fake model ten times in both ways, measure the time, and explain the difference.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: Many calls, but in a controlled way

**File:** [`ex2.py`](ex2.py)

Send 20 questions with a semaphore, a time limit and a retry, and count what worked.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 3: Find the blockers

**File:** [`ex3.py`](ex3.py)

1. The program below uses async everywhere but isn't any faster. Measure it first.
2. Find the three reasons, and write one sentence about each.
3. Repair them one at a time, and note the time after each step.

**Hints**

- Look for: a loop that waits for each call, a sleep that blocks everything, and a slow normal function.

**You're done when**

- The time falls from about 1.4 seconds to about 0.2 seconds.

---

## Exercise 4: The fastest answer wins

**File:** [`ex4.py`](ex4.py)

1. Ask three models at the same time and take the first answer that isn't an error.
2. The other calls are cancelled. Show that they really stop.
3. If all three fail, raise an error that contains all the messages.
4. Set a time limit for the whole thing.

**Hints**

- asyncio.as_completed or asyncio.wait(..., return_when=asyncio.FIRST_COMPLETED)
- task.cancel(), and then await the cancelled tasks with gather(..., return_exceptions=True).

**You're done when**

- "medium" wins, because "fast" fails, and "slow" never prints "slow has finished".

---

## Bonus: Producer and consumer

**File:** [`bonus.py`](bonus.py)

1. One task reads documents (one every 0.01 s) and puts them into a queue. Three workers take them out and "embed" them (0.05 s each).
2. The queue holds at most 5 documents, so that the memory doesn't fill up. Show that the producer has to wait.
3. At the end, all the workers stop properly, and no document is lost.
4. If embedding a document fails, it's tried a second time, and then written to a list of failures.
5. Print every 10 documents how many are done and how full the queue is.

**Hints**

- asyncio.Queue(maxsize=5), queue.join() and queue.task_done()
- One None per worker can be the signal to stop.

**You're done when**

- With 40 documents, the sum of done and failed is exactly 40.
