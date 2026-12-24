# Exercises for Topic 32: Threads, processes and the GIL

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | How many threads make sense? | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Prime numbers with processes | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Choose the right tool | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Make the race visible | [`ex4.py`](ex4.py) | to do |
| Bonus | A safe usage tracker | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: How many threads make sense?

**File:** [`ex1.py`](ex1.py)

1. Simulate 20 downloads of 0.1 seconds each.
2. Measure the time with 1, 5, 20 and 40 threads, and print a small table.
3. Explain in a comment why it doesn't get faster with more than 20.

**Hints**

- ThreadPoolExecutor(max_workers=n) and pool.map

**You're done when**

- The times are about 2.0, 0.4, 0.1 and 0.1 seconds.

---

## Exercise 2: Prime numbers with processes

**File:** [`ex2.py`](ex2.py)

1. Count the prime numbers below 200,000 in one process.
2. Split the range into 4 parts and count with ProcessPoolExecutor.
3. Both must give the same result. Print both times.
4. The four parts don't take equally long. Explain why, and find a fairer way to split.

**Hints**

- The function has to be at the top level of the file, and the start has to be under if __name__ == "__main__".
- Large numbers need more divisions than small ones.

**You're done when**

- Both ways find 17,984 prime numbers.

---

## Exercise 3: Choose the right tool

**File:** [`ex3.py`](ex3.py)

1. For each task, decide: async, threads, processes, or none of them. Give a reason in one sentence.
2. Try out two of them: write a small simulation (sleep for waiting, a loop for calculating), and measure whether you were right.

**Hints**

- Ask each time: does it wait or does it calculate, and what does the library support?

**You're done when**

- You have eight decisions with reasons, and two measurements.

---

## Exercise 4: Make the race visible

**File:** [`ex4.py`](ex4.py)

1. Run the code below several times. How much is missing?
2. Explain with the values of two threads how money gets lost.
3. Repair it with a Lock.
4. Repair it a second time without a Lock: each thread returns its own sum, and the main thread adds them up.
5. Compare the times of the two solutions.

**Hints**

- with lock: around reading AND writing, not only around writing.

**You're done when**

- Both versions always give exactly 1000.

---

## Bonus: A safe usage tracker

**File:** [`bonus.py`](bonus.py)

1. Write a class UsageTracker that many threads can use at the same time: add(model, tokens) and report().
2. report() returns the number of calls and the tokens for each model. It must never show a half-finished state.
3. Test it with 20 threads and 1,000 calls each. The sum must be exact.
4. Add a budget: add raises an error if it would be exceeded, and even with 20 threads, it's never exceeded by a single token.

**Hints**

- Checking and adding have to be under the same lock.
- report() should return a copy and not the inner dict.

**You're done when**

- 20,000 calls are counted, and the budget is never exceeded, not even in 10 runs.
