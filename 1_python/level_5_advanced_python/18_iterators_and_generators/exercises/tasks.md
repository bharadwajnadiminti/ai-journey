# Exercises for Topic 18: Iterators and generators

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | A document pipeline with generators | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Countdown, twice | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Reading page by page | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Watching a stream | [`ex4.py`](ex4.py) | to do |
| Bonus | Peek | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: A document pipeline with generators

**File:** [`ex1.py`](ex1.py)

Write four generators that clean, remove duplicates, cut and group, and connect them.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: Countdown, twice

**File:** [`ex2.py`](ex2.py)

1. Write a class Countdown(start) that delivers 3, 2, 1 in a for loop. First as an iterator with __iter__ and __next__.
2. Loop over the same object twice and note what happens the second time.
3. Write a second version Countdown2, over which you can loop as often as you like.
4. Explain the difference in a comment in two sentences.

**Hints**

- The end is signalled with raise StopIteration.
- The second version has yield in __iter__, and no __next__.

**You're done when**

- list(c) gives [3, 2, 1] and then [] for the first version, and [3, 2, 1] both times for the second.

---

## Exercise 3: Reading page by page

**File:** [`ex3.py`](ex3.py)

1. Write a generator all_documents(fetch_page) that delivers all the documents, one by one.
2. fetch_page(cursor) returns a dict with items and next_cursor. The first call uses None, and None at the end means that there's no further page.
3. Count the calls. Show that only ONE page is loaded if you take only the first document.
4. Print all the documents and the number of calls.

**Hints**

- while True, and leave the loop when next_cursor is None.
- next(all_documents(fetch_page)) takes only the first element.

**You're done when**

- 1 call for the first document, and 3 calls for all five.

---

## Exercise 4: Watching a stream

**File:** [`ex4.py`](ex4.py)

1. fake_stream delivers an answer in small pieces, as a model does.
2. Write a generator with_stats(stream) that passes on every piece unchanged, and at the end prints how many pieces there were and how long the first one took.
3. Write a generator until_stop(stream, stop) that ends as soon as the text so far contains the stop word. The stop word itself isn't passed on.
4. Print the answer while it arrives: print(piece, end="", flush=True).
5. Use both together.

**Hints**

- time.perf_counter() before the loop and at the first piece.
- In this exercise, the stop word always arrives as one complete piece. Write in a comment what would be harder if it were cut into two pieces.

**You're done when**

- The output ends before "END", and the statistics are printed.

---

## Bonus: Peek

**File:** [`bonus.py`](bonus.py)

1. Write a class Peekable that wraps any iterator.
2. peek() shows the next element without using it up. Called several times, it always shows the same one.
3. It still works in a for loop and with next().
4. At the end, peek(default) returns the default.
5. Use it to group numbers that follow each other: [1, 2, 3, 7, 8, 12] becomes [1, 2, 3], [7, 8], [12].

**Hints**

- Keep the element that has already been fetched in an attribute, and use a special object for "nothing there".
- None can be a real element. Use _EMPTY = object() instead.

**You're done when**

- It also works with an iterator that contains None.
