# 15: NumPy

**[Topic 4: Performance and data](../README.md#topic-4-performance-and-data)** · **Sub-topic 15 of 18** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [14: Memory and speed](14_memory_and_speed.md) · **Next:** [16: Pandas](16_pandas.md)

---

## Overview

NumPy calculates with whole columns and tables of numbers at once, without a loop in Python. For AI, that's essential, because an **embedding** is a list of numbers, and a search compares thousands of them.

You don't need to know NumPy beforehand. The first section begins with three numbers. If you've already worked with it, go on with [2](#2-shape-the-word-youll-see-most-often).

**After this sub-topic you can**

- calculate with arrays and read their shape
- explain `axis`, and make two arrays fit together
- write a vector search in a few lines
- say why NumPy is faster than a loop

**Why an AI Engineer needs it:** every vector database does inside what you'll build in this sub-topic. And the tensors of PyTorch behave almost exactly like NumPy arrays, so you're learning both at once.

## 1. Why not just lists?

Imagine that a model needed 1.2, 0.9 and 3.4 seconds for three questions, and you want all times in milliseconds. With a normal list, you need a loop, because `[1.2, 0.9, 3.4] * 1000` doesn't calculate anything. It repeats the list a thousand times.

**NumPy** is Python's library for calculating with large amounts of numbers. Its most important part is the **array**. An array looks like a list, but it contains only numbers of the same type, and they lie directly next to each other in memory. That's why NumPy can calculate with all of them in one go.

NumPy doesn't come with Python. Install it once in your virtual environment:

```shell
python -m pip install numpy
```

Then you make an array out of a list. NumPy is always imported under the short name `np`:

```python
import numpy as np

seconds = np.array([1.2, 0.9, 3.4])
print(seconds * 1000)          # [1200.  900. 3400.]
print(seconds.max())           # 3.4
print(seconds.mean().round(2)) # 1.83
print(len(seconds))            # 3
print(seconds[0], seconds[-1]) # 1.2 3.4
```

`seconds * 1000` has multiplied every number by 1000, without a loop. `max()` and `mean()` calculate with the whole array. Single elements are selected as in a list, with a position that begins at 0.

The point after `1200.` isn't a mistake. It shows that these are decimal numbers. All numbers in an array have the same type, and you can ask for it:

```python
print(np.array([1, 2, 3]).dtype)        # int64
print(np.array([1, 2.5, 3]).dtype)      # float64
```

In the second array, there's one decimal number, so NumPy stored all three as decimal numbers. If a text gets in between, for example because of an empty field in a CSV file, everything becomes text, and calculating is no longer possible. When a calculation with an array fails without a reason that you can see, print its `dtype` first.

Many other libraries depend on NumPy. Pandas and scikit-learn use its arrays inside, and PyTorch works in a very similar way. For AI, it's important for one reason: **embeddings are lists of numbers**, and you have to calculate with thousands of them at the same time.

A few more calculations, now with prices:

```python
import numpy as np

prices = np.array([10.0, 20.0, 30.0])
print(prices * 2)              # [20. 40. 60.]
print(prices + 1)              # [11. 21. 31.]
print(prices > 15)             # [False  True  True]
print(prices[prices > 15])     # [20. 30.]
```

A comparison gives `True` or `False` for each number. If you put this into the square brackets, NumPy keeps the numbers with `True`. This is how you filter an array.

With a list, `[10, 20, 30] * 2` would have given `[10, 20, 30, 10, 20, 30]`. NumPy calculates with **every element**, without a loop. This is called **vectorised**. It's not only shorter but also often 50 times faster, because the loop runs in optimised C code.

Two arrays of the same length are calculated element by element, the first with the first, the second with the second:

```python
tokens = np.array([1000, 400, 2500])
price_per_1000 = np.array([0.5, 0.5, 5.0])
print(tokens / 1000 * price_per_1000)          # [ 0.5  0.2 12.5]
```

That's the cost of three requests, in one line. If the two arrays have different lengths, NumPy stops with an error message, because it doesn't know what belongs together.

## 2. Shape: the word you'll see most often

So far, each array was a single row of numbers. An array can also be a table, with rows and columns. You create it from a list of lists, and `shape` tells you how large it is:

```python
matrix = np.array([
    [1.0, 2.0, 3.0],
    [4.0, 5.0, 6.0],
])
print(matrix.shape)          # (2, 3)   2 rows, 3 columns
print(matrix.sum())          # 21.0     everything
print(matrix.sum(axis=0))    # [5. 7. 9.]   down each column
print(matrix.sum(axis=1))    # [ 6. 15.]    along each row
```

`axis` confuses everybody. This helps: the axis that you name **disappears**. From `(2, 3)`, `axis=0` leaves `(3,)`, and `axis=1` leaves `(2,)`.

With embeddings, a table of `(1000, 1024)` means: 1,000 texts, and 1,024 numbers for each. When something doesn't work with vectors, always print the `shape` first. It's almost always the cause.

**axis=0 goes down the rows and leaves one value per column. axis=1 goes across the columns and leaves one value per row:**

```text
        shape (2, 3)                   sum(axis=1)

      +---+---+---+                      +----+
      | 1 | 2 | 3 |   -------------->    |  6 |
      +---+---+---+                      +----+   shape (2,)
      | 4 | 5 | 6 |   -------------->    | 15 |
      +---+---+---+                      +----+
        |   |   |
        v   v   v
      +---+---+---+
      | 5 | 7 | 9 |   sum(axis=0)
      +---+---+---+
        shape (3,)
```

**How to read this diagram**

On the left is a table with 2 rows and 3 columns, so the shape is (2, 3). There are two ways to add it up.

1. **To the right, `sum(axis=1)`:** each row is added up. 1 + 2 + 3 is 6, and 4 + 5 + 6 is 15. Two rows give two results, so the shape is (2,).
2. **Downwards, `sum(axis=0)`:** each column is added up. 1 + 4 is 5, 2 + 5 is 7, and 3 + 6 is 9. Three columns give three results, so the shape is (3,).

**A rule that helps:** the axis that you name **disappears**. From (2, 3), `axis=0` removes the 2, and (3,) is left. `axis=1` removes the 3, and (2,) is left.

If 1,000 documents with 384 numbers each are your table, `mean(axis=0)` gives you one average vector with 384 numbers.

```text
shape (2, 3)          axis=0: down the columns       axis=1: along the rows

[[1, 2, 3],           [[1, 2, 3],                    [[1, 2, 3],   ->  6
 [4, 5, 6]]            [4, 5, 6]]                     [4, 5, 6]]   -> 15
                        |  |  |
                        v  v  v
                        5  7  9     shape (3,)        shape (2,)
```

**How to read this diagram**

Here you see the same table three times, next to each other. In the middle, you add downwards, and on the right along the rows.

1. **`axis=0`:** the arrows `v` run down through all the rows. Below them are 5, 7 and 9.
2. **`axis=1`:** the arrows run to the right through all the columns. Next to them are 6 and 15.

Many people expect it the other way round, because axis 0 stands for the rows in the shape (2, 3). But the number doesn't say which rows are kept. It says in which direction you walk while adding.

**In practice:** if you aren't sure, print the shape of the result. If you've asked for the length of each of your 1,000 vectors, the result must have the shape (1000,). If it's (384,), it was the wrong axis.

## 3. Creating and selecting

```python
import numpy as np

print(np.zeros((2, 3)).shape)             # (2, 3)
print(np.arange(0, 10, 2))                # [0 2 4 6 8]

table = np.arange(12).reshape(3, 4)       # 12 numbers as 3 rows and 4 columns
print(table)
# [[ 0  1  2  3]
#  [ 4  5  6  7]
#  [ 8  9 10 11]]

print(table[1])           # [4 5 6 7]     row 1
print(table[:, 0])        # [0 4 8]       column 0
print(table[0:2, 1:3])    # rows 0 and 1, columns 1 and 2
print(table[table > 8])   # [ 9 10 11]    only where the condition is true
```

With `table[row, column]`, you select in both directions at once. A colon alone means "all".

One difference from lists causes bugs: a slice of an array **isn't a copy**. It shows the same data:

```python
part = table[0]
part[0] = 99
print(table[0, 0])                 # 99   the original has changed

separate = table[1].copy()
separate[0] = 77
print(table[1, 0])                 # 4    unchanged
```

NumPy does this in order to save memory. If you want to change something without touching the original, take `.copy()`.

## 4. Broadcasting: making different shapes fit

If two arrays don't have the same shape, NumPy stretches the smaller one, if possible:

```python
scores = np.array([[0.9, 0.5],
                   [0.6, 0.8],
                   [0.3, 0.2]])             # shape (3, 2)

weights = np.array([0.7, 0.3])              # shape (2,)
print(scores * weights)                     # each row is multiplied by the weights
# [[0.63 0.15]
#  [0.42 0.24]
#  [0.21 0.06]]

best = scores.max(axis=1, keepdims=True)    # shape (3, 1)
print((scores / best).round(2))             # each row divided by its own largest value
# [[1.   0.56]
#  [0.75 1.  ]
#  [1.   0.67]]
```

The rule: compare the shapes from the **right**. Two sizes fit if they're the same, or if one of them is 1.

| Shapes | Do they fit? | Result |
|---|---|---|
| `(3, 2)` and `(2,)` | yes | `(3, 2)` |
| `(3, 2)` and `(3, 1)` | yes | `(3, 2)` |
| `(3, 2)` and `(3,)` | **no** | error |

The last case is the most common error message for beginners: `operands could not be broadcast together`. Usually, `keepdims=True` is missing. It keeps the size 1 in the shape.

```text
(3, 1)       (1, 4)  ->  (3, 4)            each size of 1 is stretched

[1]          [10 20 30 40]                 [11 21 31 41]
[2]     +                            =     [12 22 32 42]
[3]                                        [13 23 33 43]

(3, 4) + (4,)   fits: 4 and 4 are the same
(3, 4) + (3,)   error: 4 and 3 are different, and neither is 1
```

**How to read this diagram**

You add two arrays that have different shapes. NumPy stretches the smaller sizes so that both fit.

1. **The left one** has the shape (3, 1), so three rows with one number each. The single column is repeated four times.
2. **The right one** has the shape (1, 4), so one row with four numbers. This row is repeated three times.
3. **The result** has the shape (3, 4). In row 2, column 3 is 2 + 30, so 32.

Nothing is really copied. NumPy only calculates as if it were.

The last two lines show the rule: compare the shapes **from the right**. Each pair must be the same, or one of them must be 1. (3, 4) and (4,) fit. (3, 4) and (3,) don't fit, because 4 and 3 are different.

**Be careful:** sometimes it fits by accident, and you get a huge table instead of an error. So check the shape.

## 5. Similarity: the heart of every vector search

```mermaid
flowchart LR
    Q["Question"] --> E["Embedding<br/>a list of numbers"]
    E --> C["Compare with the<br/>vectors of all documents"]
    D["Documents, already stored<br/>as a table of vectors"] --> C
    C --> K["Take the k<br/>most similar ones"]
```

**How to read this diagram**

Two ways lead into the middle. The upper one runs with every question, and the lower one was done in advance.

1. **The question is turned into an embedding,** a list of numbers that describes its meaning.
2. **The documents have already been stored as vectors.** They're a table in which each row is a document. This work is done only once.
3. **Compare:** the vector of the question is compared with every row of the table. With NumPy, that's a single line: `table @ question`.
4. **Take the k best ones:** for example, the 5 documents with the highest values. They're what the model gets as context.

That's the heart of every vector search. A vector database does the same thing. It only has a trick for not having to look at every single row when there are millions of them.

How similar are two texts? You turn both into embeddings and measure the angle between them. That's the **cosine similarity**. 1 means the same direction, 0 means they have nothing to do with each other.

```python
def cosine(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

leave = np.array([0.9, 0.1, 0.0])       # "How much leave do I get?"
holiday = np.array([0.8, 0.2, 0.1])     # "Number of holidays per year"
vpn = np.array([0.0, 0.1, 0.9])         # "Set up the VPN"

print(round(cosine(leave, holiday), 2))    # 0.98
print(round(cosine(leave, vpn), 2))        # 0.01
```

- `a @ b` is the **dot product**: multiply the pairs of numbers and add everything up. It's large if both have large values in the same places.
- `np.linalg.norm(a)` is the length of the vector. Dividing by it makes sure that only the direction counts.

Now for all documents at once, without a loop:

```python
documents = ["Number of holidays per year", "Set up the VPN", "Submit a leave request"]
vectors = np.array([[0.8, 0.2, 0.1], [0.0, 0.1, 0.9], [0.9, 0.3, 0.1]])

def normalise(matrix):
    return matrix / np.linalg.norm(matrix, axis=-1, keepdims=True)

def search(query, vectors, k=2):
    scores = normalise(vectors) @ normalise(query)     # one score for each document
    best = np.argsort(scores)[::-1][:k]                # the k largest, best first
    return [(documents[i], round(float(scores[i]), 2)) for i in best]

print(search(leave, vectors))
# [('Number of holidays per year', 0.98), ('Submit a leave request', 0.97)]
```

- `argsort` gives the **positions** in ascending order and not the values. `[::-1]` turns it around.
- `keepdims=True` keeps the shape as `(3, 1)`, so that every row is divided by its own length.

Six lines, and you've built a **vector database**, only a very small one. OpenSearch and pgvector do the same thing, but with a clever index, so that they don't have to compare with every single document.

**Similar texts point in a similar direction. The smaller the angle, the closer the cosine is to 1:**

```text
  ^  "Set up the VPN"
  |
  |                                     "Number of holidays per year"
  |                                  . >
  |  large angle:                . '
  |  cosine close to 0       . '
  |                      . '                 "How much leave do I get?"
  |                  . '              _ . - >
  |              . '          _ . - '
  |          . '      _ . - '      small angle: cosine 0.98
  |      . '  _ . - '
  |  . ' - '
  +
```

**How to read this diagram**

Each arrow is a text, and its direction is its meaning. In reality, a vector has hundreds of dimensions, but the picture works in the same way with two.

1. **"Number of holidays per year" and "How much leave do I get?"** point in nearly the same direction. The angle between them is small, and the cosine is 0.98. And that although the two sentences hardly have a word in common.
2. **"Set up the VPN"** points in a completely different direction. The angle is large, and the cosine is close to 0.

So the search doesn't compare letters. It compares directions. A search for the word "leave" would never have found the first sentence.

Only the direction counts here, not the length of the arrow. That's why vectors are often brought to length 1 first. After that, the simple product of the two is already the cosine.

## 6. How fast is it?

```python
import time

rng = np.random.default_rng(0)
a = rng.random(1_000_000)

start = time.perf_counter()
slow = sum(x * x for x in a.tolist())
loop = time.perf_counter() - start

start = time.perf_counter()
fast = float(a @ a)
vectorised = time.perf_counter() - start

print(round(slow, 3) == round(fast, 3), loop > vectorised * 5)     # True True
```

There are three reasons for the difference. The numbers lie directly next to each other in memory. The loop runs in compiled code. And several numbers are calculated with one instruction.

`default_rng(0)` creates random numbers with a fixed start. Each run then gives the same numbers, which is important for experiments.

## 7. Memory: how large is an index?

```python
vectors = np.zeros((100_000, 1024), dtype=np.float32)
print(vectors.nbytes / 1e6)            # 409.6
```

409.6 MB for 100,000 passages with 1,024 numbers each. With `float64`, which is NumPy's default, it would be twice as much, without a better search. That's why embeddings are always stored as `float32` or even smaller. This calculation is popular in system design interviews: **number × dimensions × 4 bytes**.

## How an AI Engineer uses this

A complete small index, with filtering by permission. Before searching, only the documents are selected that the user is allowed to see:

```python
class VectorIndex:
    def __init__(self, vectors, texts, teams):
        vectors = np.asarray(vectors, dtype=np.float32)
        self.vectors = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
        self.texts = np.array(texts)
        self.teams = np.array(teams)

    def search(self, query, team, k=2):
        allowed = np.flatnonzero(self.teams == team)            # the row numbers that are allowed
        query = np.asarray(query, dtype=np.float32)
        scores = self.vectors[allowed] @ (query / np.linalg.norm(query))
        best = np.argsort(-scores)[:k]
        return [(str(self.texts[allowed[i]]), round(float(scores[i]), 2)) for i in best]

index = VectorIndex(
    vectors=[[0.9, 0.1], [0.8, 0.3], [0.1, 0.9]],
    texts=["leave policy", "salary bands", "vpn guide"],
    teams=["all", "hr", "all"],
)
print(index.search([1.0, 0.2], team="all"))
# [('leave policy', 1.0), ('vpn guide', 0.3)]
```

"salary bands" would fit the question well, but it doesn't appear, because the user isn't in the HR team. The vectors are normalised once when the index is built, so each search only needs a single multiplication.

## Common mistakes

- Mixing up `axis=0` and `axis=1`. Print the `shape`.
- Comparing embeddings from two different models. The numbers don't fit together.
- Changing a slice and changing the original with it.
- Forgetting `keepdims=True` when dividing rows by their length.
- Comparing arrays with `if a == b`. This gives an array of truth values. Use `np.allclose(a, b)`.
- Adding elements to an array one by one with `np.append`. Each time, everything is copied. Collect in a list, and convert it at the end.

## Interview questions with answers

**Question 1: Why is NumPy faster than a Python loop?**

**Answer:** The numbers are stored directly next to each other and all have the same type. The loop runs in compiled C code and calculates several numbers at once. A Python list only contains references to objects, and Python has to check the type of each one.

**Why it matters:** For a search over a million vectors, it's the difference between minutes and milliseconds.

**Real example:** A search in a loop over 50,000 documents took 9 seconds. As one matrix multiplication, it took a few milliseconds.

**Follow-up:** When doesn't NumPy help? **Answer:** With very small amounts of data, and if every step depends on the result of the one before.

---

**Question 2: What does cosine similarity measure, and why isn't the simple distance enough?**

**Answer:** It measures the angle between two vectors, so only the direction and not the length. 1 means the same direction, 0 means unrelated.

**Why it matters:** With text embeddings, the meaning is mainly in the direction. The length can depend on other things, such as the length of the text.

**Real example:** A short question and a long paragraph on the same topic point in the same direction, although their vectors can have different lengths.

**Follow-up:** What happens if all the vectors are normalised? **Answer:** Then the dot product and the cosine are the same, and you save the division. That's why most vector databases do it.

---

**Question 3: You have 2 million passages with 1,536 dimensions. How much memory does the index need?**

**Answer:** 2,000,000 × 1,536 × 4 bytes are about 12.3 GB, only for the numbers. The structure for a fast search and the texts come on top of that.

**Why it matters:** This tells you whether one server is enough and what it costs.

**Real example:** With 8-bit numbers instead of 32-bit ones, it's about 3 GB, with a slightly worse search. Many databases offer this under the name quantisation.

**Follow-up:** How do you speed up the search? **Answer:** With an index such as HNSW, which only looks at a small part of the vectors. It sometimes misses a hit, but it's many times faster.

### More questions, short answers

1. **What's cosine similarity?** A measure of whether two vectors point in the same direction. The dot product divided by both lengths.
2. **Why is NumPy faster than a loop?** The numbers are stored next to each other in memory, and the loop runs in compiled code.

## Quick revision

| Code | Meaning |
|---|---|
| `a.shape` | Rows and columns. Always print this first |
| `a.sum(axis=0)` | One value per column |
| `a.sum(axis=1)` | One value per row |
| `a @ b` | Dot product or matrix multiplication |
| `np.linalg.norm(a, axis=1, keepdims=True)` | The length of each row |
| `np.argsort(-scores)[:k]` | Positions of the k largest |
| `a[a > 0.5]` | Only the values that fit |

## Quick self-check

1. A table has the shape `(500, 1024)`. What shape does `.mean(axis=0)` have?
2. Do the shapes `(5, 3)` and `(5,)` fit together?
3. You change `b = a[:3]`. Does `a` change?

<details>
<summary>Answers</summary>

1. `(1024,)`. The axis that you name disappears.
2. No. Compared from the right, 3 and 5 don't match. `(5, 1)` would fit.
3. Yes. A slice shows the same data. Use `.copy()`.

</details>

## Resources

- [NumPy: the absolute basics for beginners](https://numpy.org/doc/stable/user/absolute_beginners.html): the official introduction, with many pictures
- [NumPy: broadcasting](https://numpy.org/doc/stable/user/basics.broadcasting.html): the rules with examples
- [NumPy: copies and views](https://numpy.org/doc/stable/user/basics.copies.html): when data is shared

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Performance and data.

**Previous:** [14: Memory and speed](14_memory_and_speed.md) · **Next:** [16: Pandas](16_pandas.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_04_performance_and_data/15_numpy.md)*
