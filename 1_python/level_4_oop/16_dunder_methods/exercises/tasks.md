# Exercises for Topic 16: Dunder methods

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | A dataset that behaves like a list | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Adding up token usage | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Equal and unique | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | A pipeline with | [`ex4.py`](ex4.py) | to do |
| Bonus | A small vector class | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: A dataset that behaves like a list

**File:** [`ex1.py`](ex1.py)

1. Write a class ChunkCollection that's created from a list of texts.
2. Make these work: len(c), c[0], c[-1], c[1:3], "text" in c and a for loop.
3. A slice returns a ChunkCollection again and not a list.
4. __repr__ shows the number and the first 20 characters of the first text.

**Hints**

- With a slice, __getitem__ receives a slice object. isinstance(position, slice) tells you.

**You're done when**

- type(c[1:3]).__name__ is ChunkCollection.

---

## Exercise 2: Adding up token usage

**File:** [`ex2.py`](ex2.py)

1. Write a class Usage(input_tokens, output_tokens).
2. Usage + Usage gives a new Usage with both sums. The originals stay the same.
3. Usage * 30 gives thirty times the usage, for a forecast.
4. sum(usages) works.
5. Usage + "text" raises a TypeError, without you raising it yourself.

**Hints**

- sum starts with 0, so 0 + usage is calculated first. That's __radd__.
- Return NotImplemented for types that you don't know.

**You're done when**

- The sum of the three below is 4500 and 1150.

---

## Exercise 3: Equal and unique

**File:** [`ex3.py`](ex3.py)

1. Write a class Source(file, page). Two sources are equal if the file name (ignoring upper and lower case) and the page are the same.
2. Make sure that they can be used in a set and as keys in a dict.
3. Remove the duplicates from the list below, and count how often each source was used.
4. Sort the sources by file and then by page, without key=.
5. Explain in a comment what happens if __hash__ uses fields that __eq__ ignores.

**Hints**

- Use the same tuple in __eq__, __hash__ and __lt__. Put it into a method _key().

**You're done when**

- 3 different sources are left.

---

## Exercise 4: A pipeline with

**File:** [`ex4.py`](ex4.py)

1. Write a class Step(function) so that step(value) calls the function.
2. step_a | step_b gives a new Step that first runs a and then b.
3. Build clean | shorten | number_of_words from the functions below and call the pipeline with one text.
4. Also allow a normal function on the right side: step | len
5. __repr__ shows the names of all the steps: clean | shorten | number_of_words

**Hints**

- | calls __or__, brackets call __call__.
- If the right side isn't a Step but callable, wrap it first.

**You're done when**

- The pipeline returns 5 for "  RAG adds documents to the prompt before the call  ".

---

## Bonus: A small vector class

**File:** [`bonus.py`](bonus.py)

1. Write a class Vector that makes these work: v + w, v - w, v * 2, 2 * v, v @ w (dot product), abs(v) (length), v == w, len(v), v[0].
2. Compare floats in == with math.isclose.
3. Vectors of different lengths raise a ValueError with a clear message.
4. Write cosine(v, w) using only your own operators.

**Hints**

- 2 * v needs __rmul__, @ is __matmul__, abs() is __abs__.

**You're done when**

- cosine(Vector([3, 4]), Vector([6, 8])) is 1.0.
