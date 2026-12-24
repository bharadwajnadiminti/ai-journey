# Exercises for Topic 33: Memory and speed

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | A cache with a limit | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Find the slow part | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Name the complexity | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Who's holding on? | [`ex4.py`](ex4.py) | to do |
| Bonus | How does it grow? | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: A cache with a limit

**File:** [`ex1.py`](ex1.py)

1. Write a class LimitedCache(max_entries) with get(key) and put(key, value). If it's full, the oldest entry is removed.
2. Use tracemalloc to show that the memory stops growing: measure after 1,000, 5,000 and 10,000 entries.
3. Compare with a normal dict.
4. Change it so that the entry that hasn't been USED for the longest time is removed.

**Hints**

- dicts keep their order, and next(iter(d)) is the oldest key.
- tracemalloc.get_traced_memory()[0] is the current value.

**You're done when**

- With the limit, the three values are nearly the same, and with the dict they grow.

---

## Exercise 2: Find the slow part

**File:** [`ex2.py`](ex2.py)

1. Write down your guess first: which function takes the most time?
2. Measure with cProfile, and copy the three most important lines of the report into a comment.
3. Repair the slowest function. The result must stay the same.
4. Write down both times and the factor.

**Hints**

- python -m cProfile -s tottime ex2.py
- What does "in" do with a list?

**You're done when**

- The program is at least 10 times faster.

---

## Exercise 3: Name the complexity

**File:** [`ex3.py`](ex3.py)

1. Write the time complexity of each function in a comment, with a reason.
2. Check your answers: measure with 1,000, 2,000 and 4,000 elements. If the size doubles, does the time double, quadruple, or stay the same?
3. Write a faster version of c and d.

**Hints**

- Look for hidden loops.
- For very fast functions, repeat the call 1,000 times.

**You're done when**

- Your measurements fit your answers, and the new versions of c and d are O(n).

---

## Exercise 4: Who's holding on?

**File:** [`ex4.py`](ex4.py)

1. In the code below, the documents are deleted, but the memory isn't freed. Show this with sys.getrefcount or a weakref.
2. Find the two places that still refer to the documents.
3. Repair both.
4. Show that the objects are really gone.

**Hints**

- weakref.ref(obj)() returns None when the object no longer exists.
- A bound method such as doc.show also refers to its object.

**You're done when**

- The weak reference returns None after del.

---

## Bonus: How does it grow?

**File:** [`bonus.py`](bonus.py)

1. Write growth(function, make_input, sizes), which measures a function for several sizes and prints a table.
2. Let it guess the complexity from the measurements: O(1), O(n), O(n log n) or O(n²).
3. Test it with sorted, with a sum, with a dict lookup and with a double loop.
4. Say in a comment when the guess is unreliable, and why.

**Hints**

- If the size doubles, the time grows by the factor 2 ** k. k = log2(t2 / t1).
- Take the smallest of several measurements and not the average. Other programs only ever make it slower.

**You're done when**

- The four functions are recognised correctly in at least 4 of 5 runs. (O(n) and O(n log n) may be confused.)
