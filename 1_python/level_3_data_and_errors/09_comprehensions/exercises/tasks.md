# Exercises for Topic 09: Comprehensions

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Cleaning retrieved chunks | [`ex1.py`](ex1.py) | solved and reviewed |
| Exercise 2 | Loops into comprehensions | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Build a lookup table | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Flatten and count | [`ex4.py`](ex4.py) | to do |
| Bonus | A confusion table in one line | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Cleaning retrieved chunks

**File:** [`ex1.py`](ex1.py)

Clean, filter and label the results of a vector search, with one comprehension per task.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 2: Loops into comprehensions

**File:** [`ex2.py`](ex2.py)

1. Rewrite each of the four loops below as a comprehension.
2. Check with == that your result is the same as the result of the loop.
3. One of the four should stay a loop. Say which one, and why.

**Hints**

- What's appended goes to the front, the loop comes next, the filter goes to the end.
- Look for a loop that does more than build a collection.

**You're done when**

- Three comparisons print True, and you've given a reason for the fourth.

---

## Exercise 3: Build a lookup table

**File:** [`ex3.py`](ex3.py)

1. Build a dict by_id: document id to the whole document.
2. Build a dict titles: id to title, only for documents that are published.
3. Turn titles around: title to id.
4. Print the documents that the search found, in the order of found_ids. Skip ids that don't exist.

**Hints**

- {doc["id"]: doc for doc in documents}
- "in by_id" checks the keys.

**You're done when**

- Part 4 prints "Leave policy" and then "VPN guide".

---

## Exercise 4: Flatten and count

**File:** [`ex4.py`](ex4.py)

1. The search ran once for each of three questions. Make one list out of all the hits.
2. Build the set of all sources.
3. Build a dict: source to number of hits.
4. Build a list of (question, best source) for each question. Questions without hits get None.

**Hints**

- Two "for" in one comprehension: read them from left to right, like nested loops.
- max(hits, key=...) needs at least one element. Choose with if/else at the front.

**You're done when**

- hr.pdf appears 3 times, and the third question has None.

---

## Bonus: A confusion table in one line

**File:** [`bonus.py`](bonus.py)

1. Build a dict: (expected, predicted) to number of cases, with a comprehension.
2. Build from it the accuracy per expected label.
3. Then write the same thing with a loop. Decide which version you'd rather read in a review, and give a reason in a comment.

**Hints**

- pairs = list(zip(expected, predicted)), and pairs.count(p) counts one pair.
- set(pairs) gives you every pair once.

**You're done when**

- ("spam", "ham") appears once, and the accuracy for spam is 0.667.
