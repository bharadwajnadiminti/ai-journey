# Exercises for Topic 34: NumPy

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | A small vector search | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Without a loop | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Predict the shape | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Find duplicate documents | [`ex4.py`](ex4.py) | to do |
| Bonus | Sort by meaning | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: A small vector search

**File:** [`ex1.py`](ex1.py)

Write a search over embeddings with cosine similarity, and measure its quality with recall@k.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: Without a loop

**File:** [`ex2.py`](ex2.py)

1. Each row is a question, and each column is a model. The values are the scores.
2. Without for loops, calculate: the average per model, the best model for each question (as a number), and how many questions each model wins.
3. Set all the scores below 0.2 to 0, in a copy. The original stays the same.
4. Normalise each model so that its scores are between 0 and 1: (x - min) / (max - min).
5. Print the shape after every step.

**Hints**

- argmax(axis=1), np.bincount, np.where, min(axis=0)

**You're done when**

- The wins are [2 1 1], and part 4 has the shape (4, 3).

---

## Exercise 3: Predict the shape

**File:** [`ex3.py`](ex3.py)

1. For each expression, first write in a comment which shape comes out, or whether there's an error.
2. Then check it.
3. Repair the ones with an error, so that something sensible comes out.

**Hints**

- Compare the shapes from the right. 1 fits everything.

**You're done when**

- You've explained every wrong prediction in one sentence.

---

## Exercise 4: Find duplicate documents

**File:** [`ex4.py`](ex4.py)

1. Calculate the cosine similarity of all the documents with each other in one step.
2. Print all the pairs with a similarity above 0.98, each pair only once and no document with itself.
3. How much memory would the result need for 100,000 documents? Calculate it, and suggest in a comment what to do instead.

**Hints**

- After normalising: similarities = v @ v.T
- np.triu(matrix, k=1) only keeps the part above the diagonal. np.argwhere finds the positions.

**You're done when**

- The planted pairs (3, 17) and (5, 40) are found, and no others.

---

## Bonus: Sort by meaning

**File:** [`bonus.py`](bonus.py)

1. Write k-means yourself: choose k starting points, assign each vector to the nearest one, move each point to the centre of its group, and repeat until nothing changes.
2. Use no loop over the individual vectors.
3. Test it with the three groups of points below.
4. Deal with the case in which a group becomes empty.
5. What could you use this for with the questions of your users? Write two sentences.

**Hints**

- distances = np.linalg.norm(points[:, None] - centres[None], axis=2) has the shape (number, k).

**You're done when**

- It ends after a few rounds, and the three groups have 30 points each. (With an unlucky start, try another seed, and explain why this can happen.)
