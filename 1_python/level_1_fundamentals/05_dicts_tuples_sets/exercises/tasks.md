# Exercises for Topic 05: Dicts, tuples and sets

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Word counter | [`ex1.py`](ex1.py) | solved and reviewed |
| Exercise 2 | Mini eval harness | [`ex2.py`](ex2.py) | solved and reviewed |
| Exercise 3 | Read a nested API answer | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Which documents changed? | [`ex4.py`](ex4.py) | to do |
| Bonus | Merge the results of two searches | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Word counter

**File:** [`ex1.py`](ex1.py)

Count how often each word appears in a text, and print the most frequent ones.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 2: Mini eval harness

**File:** [`ex2.py`](ex2.py)

Compare predicted answers with expected ones and report the accuracy and the failures.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 3: Read a nested API answer

**File:** [`ex3.py`](ex3.py)

1. Print the text of the first choice, the total number of tokens and the finish reason.
2. Do the same for answer_2, in which parts are missing. Use "" and 0 as defaults.
3. No KeyError and no IndexError may occur.

**Hints**

- .get("usage", {}).get("total", 0) reads two levels safely.
- choices can be an empty list. Check that before you use [0].

**You're done when**

- Both answers are printed with the same code, for example in a loop over both.

---

## Exercise 4: Which documents changed?

**File:** [`ex4.py`](ex4.py)

1. Yesterday's and today's index are given as dicts: file name to version.
2. Print four sorted lists: new files, deleted files, changed files and unchanged files.
3. Use sets for new and deleted.

**Hints**

- d.keys() can be used like a set: today.keys() - yesterday.keys().
- For "changed", look at the names that are in both, and compare the versions.

**You're done when**

- new: faq.pdf, deleted: old.pdf, changed: hr.pdf, unchanged: it.pdf

---

## Bonus: Merge the results of two searches

**File:** [`bonus.py`](bonus.py)

1. Keyword search and vector search each return a list of document names, best first.
2. Every document gets 1 / (60 + position) points per list, with positions starting at 1. If it's in both lists, add the points.
3. Print the documents with their points, best first, with 5 decimal places.
4. This method is called reciprocal rank fusion, and it's used in real hybrid search. Explain in a comment why a document that's in both lists wins.

**Hints**

- points[name] = points.get(name, 0) + ...
- enumerate(results, start=1) gives you the position.
- sorted(points, key=points.get, reverse=True)

**You're done when**

- b.pdf is in first place with 0.03252.
