# Exercises for Topic 22: collections, itertools and functools

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Word statistics | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | A plan for experiments | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | The last messages of every chat | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Combine three sources | [`ex4.py`](ex4.py) | to do |
| Bonus | A sliding window | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Word statistics

**File:** [`ex1.py`](ex1.py)

1. Print the 5 most frequent words of the text, without the stop words.
2. Upper and lower case and punctuation make no difference.
3. Group all the different words by their first letter with a defaultdict, sorted by letter.
4. Print what share of all the words the most frequent one has.

**Hints**

- word.strip(".,!?").lower() cleans a word.
- counter.total() is the sum of all counts.

**You're done when**

- "documents" is in first place with 4.

---

## Exercise 2: A plan for experiments

**File:** [`ex2.py`](ex2.py)

1. Create all the combinations of the models, temperatures and prompts with product.
2. Turn each one into a dict with the keys model, temperature and prompt.
3. Split them into batches of 5 and print the number and the size of each batch.
4. Skip combinations with "large" and temperature 1.0, because they're too expensive.
5. Before you do anything, print how many calls this makes with 200 questions.

**Hints**

- itertools.batched exists since Python 3.12.
- enumerate(..., start=1) numbers the batches.

**You're done when**

- 10 combinations are left, in 2 batches, which makes 2000 calls.

---

## Exercise 3: The last messages of every chat

**File:** [`ex3.py`](ex3.py)

1. Each message belongs to a chat. Keep only the last 3 messages per chat.
2. Use a defaultdict in which every value is a deque with maxlen=3.
3. Count with a Counter how many messages each chat had in total.
4. Print for each chat: "a: 5 messages, last: m5, m7, m8".

**Hints**

- defaultdict needs a function without arguments: lambda: deque(maxlen=3)

**You're done when**

- Chat b shows 2 messages, chat a shows 5.

---

## Exercise 4: Combine three sources

**File:** [`ex4.py`](ex4.py)

1. Go through all three lists one after the other with chain, without creating a new list.
2. Take only the first 5 elements of an endless generator with islice.
3. Compare each score with the one before it with pairwise, and print the differences.
4. Build the running total of the costs with accumulate. Print after which call the budget is exceeded.

**Hints**

- from itertools import accumulate, chain, count, islice, pairwise

**You're done when**

- The differences are 0.05, -0.02 and 0.09, and the budget is exceeded after call 4.

---

## Bonus: A sliding window

**File:** [`bonus.py`](bonus.py)

1. Write a class RateLimiter(max_calls, seconds) with the method allow(now).
2. It returns True if fewer than max_calls calls were allowed in the last `seconds`, and otherwise False.
3. Calls that were refused don't count.
4. Keep the times in a deque, and remove the old ones from the left first.
5. Extend it so that each user has their own limit.

**Hints**

- Pass the time in as a number. Then you can test it without waiting.
- while times and times[0] <= now - seconds: times.popleft()

**You're done when**

- With max_calls=2 and seconds=10, the times 0, 1, 2, 10, 11, 11 give True, True, False, True, True, False.
