# Exercises for Topic 1: Search with meaning

[All topics](../../README.md)

**Sub-topics:** [1: What RAG is and when to use it](../01_rag_overview.md) · [2: Embeddings](../02_embeddings.md) · [3: Loading and chunking documents](../03_chunking.md) · [4: Vector databases](../04_vector_databases.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | The first version, on your own documents | [1](../01_rag_overview.md) | [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | Get to know embeddings | [2](../02_embeddings.md) | [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | Dividing, compared | [3](../03_chunking.md) | [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | Search with a real database | [4](../04_vector_databases.md) | [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) | to do |
| Bonus | HNSW, one level higher | [4](../04_vector_databases.md), [2](../02_embeddings.md) | [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: The first version, on your own documents

**File:** [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) · **Sub-topics:** [1](../01_rag_overview.md)

Build the 40 lines from the notes again, this time with documents that you know.

**The full task**

```text
1. Choose a subject with at least 15 pages of text (documentation of a tool, rules of a club, your notes).
2. BEFORE you program: write 25 questions with the right answer and the place where it's written.
   5 of them have no answer in the documents.
3. Build the first version: divide by paragraphs, embeddings (API or sentence-transformers), top 3.
4. For each question: was the right passage found? Was the answer right?
5. In ex1.md: a table with the six places of failure from the notes, and how often each occurred.
```

**Hints**

- `all-MiniLM-L6-v2` runs on every laptop. Without it, a word search is good enough for the start.
- Search and answer are judged separately.

**Expected result**

- Probably 60 to 75 percent. You can say what the most frequent cause of mistakes is.

---

## Exercise 2: Get to know embeddings

**File:** [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) · **Sub-topics:** [2](../02_embeddings.md)

Find out what your embedding model understands, and what it doesn't.

**The full task**

```text
1. Write 40 pairs of sentences in 8 groups: same meaning in other words, opposite ("with" / "without"),
   other number, other name, question and answer, another language, code and description, unrelated.
2. Calculate the similarity for each pair. Print the average, minimum and maximum per group.
3. Compare two models.
4. Which groups can the model not tell apart from "same meaning"? Give an example in which this would do
   harm in a real system.
5. Shorten the vectors to 256 and 128 numbers (then normalise again). What changes?
```

**Hints**

- A small table with bars made of `#` characters shows it at a glance.
- Shortening only works well with models that were trained for it. Can you see this?

**Expected result**

- Opposites and other numbers get nearly the same values as sentences with the same meaning.

---

## Exercise 3: Dividing, compared

**File:** [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py), [`ex3.md`](ex3.md) · **Sub-topics:** [3](../03_chunking.md)

Write three splitters, and let the numbers decide.

**The full task**

```text
1. fixed(text, size, overlap), by_structure(text, maximum), parent_child(text, small, large)
2. All of them return chunks with id, document, path of headings, position, text.
3. Tests: no text is lost, no table row and no code block is cut, every chunk is below the maximum,
   the heading path is right at three levels.
4. Measure recall@3 with your 25 questions for: fixed 200 / 400 / 800, by_structure, parent_child,
   and by_structure without the headings in the embedded text.
5. In ex3.md: the table, the three worst chunks (printed in full), and your choice with a reason.
```

**Hints**

- A question counts as found if the chunk contains the right sentence, not the right id. The ids are different for each splitter.

**Expected result**

- By structure with headings is ahead of a fixed size. The headings alone bring several points.

---

## Exercise 4: Search with a real database

**File:** [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) · **Sub-topics:** [4](../04_vector_databases.md)

Put your chunks into a vector database, and prove that filters and updates work.

**The full task**

```text
1. A class VectorStore with upsert(chunks), delete_document(id), search(vector, k, filters).
   Implement it twice: Qdrant with ":memory:", and exactly with NumPy.
2. The same tests run against both: order, filter by department, strict filter with only 1 percent
   fitting, replacing a document, deleting a document, an empty database.
3. Generate 50,000 random vectors in 100 groups. Measure search time and recall@10 compared with the
   exact search, for three values of the search effort (hnsw_ef).
4. Print the table, and choose a setting for "at least 97 percent, as fast as possible".
```

**Hints**

- `pytest.fixture(params=[...])` runs every test with both.
- Qdrant in memory mode searches exactly. For real HNSW numbers, start the server, or use `hnswlib` or `faiss`.

**Expected result**

- Both classes pass the same tests. You have a curve of time against recall.

---

## Bonus: HNSW, one level higher

**File:** [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [4](../04_vector_databases.md), [2](../02_embeddings.md)

Extend the small graph search from the notes to several levels.

**The full task**

```text
1. Each point gets a random highest level (each level with about a sixteenth of the points below it).
2. insert(point): from the top to the bottom, always to the nearest neighbour; on each level from its own
   highest one down, connect it with the m nearest ones found.
3. search(query, k, ef): at the top with a single candidate, at the bottom with ef.
4. Compare with 10,000 points: exact search, only one level, several levels. Recall and share of the
   points compared.
5. In bonus.md: explain in your own words why the levels help, and what happens if m is very small.
```

**Hints**

- Level: `int(-math.log(random.random()) / math.log(16))`.
- Limit the number of connections per point, or the search gets slower and slower.

**Expected result**

- More than 90 percent recall with less than 5 percent of the points compared.
