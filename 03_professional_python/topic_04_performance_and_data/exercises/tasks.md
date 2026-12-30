# Exercises for Topic 4: Performance and data

[All topics](../../README.md)

**Sub-topics:** [12: async and await](../12_async.md) · [13: Threads, processes and the GIL](../13_threads_processes_gil.md) · [14: Memory and speed](../14_memory_and_speed.md) · [15: NumPy](../15_numpy.md) · [16: Pandas](../16_pandas.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | Many calls, but in a controlled way | [12](../12_async.md) | [`ex1.py`](ex1.py) |
| Exercise 2 | Prime numbers with processes | [13](../13_threads_processes_gil.md) | [`ex2.py`](ex2.py) |
| Exercise 3 | Find the slow part | [14](../14_memory_and_speed.md) | [`ex3.py`](ex3.py) |
| Exercise 4 | A small vector search | [15](../15_numpy.md) | [`ex4.py`](ex4.py) |
| Bonus | Which model is worth it? | [16](../16_pandas.md) | [`bonus.py`](bonus.py) |

---

## Exercise 1: Many calls, but in a controlled way

**File:** [`ex1.py`](ex1.py) · **Sub-topics:** [12](../12_async.md)

Send 20 questions with a semaphore, a time limit and a retry, and count what worked.

**The full task**

```text
unreliable_model below behaves like a real service: sometimes it's busy, and one question
never gets an answer. You process all 20 questions without a single one being lost.

1. ask_safely(limit, question) -> dict
     - at most 5 calls at the same time, with a semaphore
     - a time limit of 0.5 seconds for each attempt
     - up to 3 attempts for ConnectionError. A timeout is NOT tried again.
     - between the attempts, wait 0.05 and then 0.1 seconds
     - always returns {"question": ..., "answer": ... or None, "error": ... or None,
       "attempts": ...}. It never raises an error.

2. main()
     Sends all the questions and prints:
        20 questions: 19 answered, 1 failed
        attempts in total: 27
        most calls at the same time: 5
     and below it, each failed question with the reason.

Then:
  1. Change the limit to 1 and to 20, and measure the time each time. Write the three
     times in a comment.
  2. Should the waiting time between attempts be inside or outside of "async with limit"?
     What's the difference? (comment)

Hints:
  - busiest is counted by the fake model itself. You only have to print it.
  - Reset calls and busiest before you measure again.
  - async with asyncio.timeout(0.5): raises a TimeoutError.
```

**Expected result**

- 20 questions: 19 answered, 1 failed. 27 attempts in total, and at most 5 calls at the same time.

---

## Exercise 2: Prime numbers with processes

**File:** [`ex2.py`](ex2.py) · **Sub-topics:** [13](../13_threads_processes_gil.md)

1. Count the prime numbers below 200,000 in one process.
2. Split the range into 4 parts and count with ProcessPoolExecutor.
3. Both must give the same result. Print both times.
4. The four parts don't take equally long. Explain why, and find a fairer way to split.

**Hints**

- The function has to be at the top level of the file, and the start has to be under if __name__ == "__main__".
- Large numbers need more divisions than small ones.

**Expected result**

- Both ways find 17,984 prime numbers.

---

## Exercise 3: Find the slow part

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [14](../14_memory_and_speed.md)

1. Write down your guess first: which function takes the most time?
2. Measure with cProfile, and copy the three most important lines of the report into a comment.
3. Repair the slowest function. The result must stay the same.
4. Write down both times and the factor.

**Hints**

- python -m cProfile -s tottime ex3.py
- What does "in" do with a list?

**Expected result**

- The program is at least 10 times faster.

---

## Exercise 4: A small vector search

**File:** [`ex4.py`](ex4.py) · **Sub-topics:** [15](../15_numpy.md)

Write a search over embeddings with cosine similarity, and measure its quality with recall@k.

**The full task**

```text
Each row of vectors is the embedding of the document with the same position.

1. normalise(matrix)              every row gets the length 1, as in the notes. But here, a row
                                  of only zeros must not cause a division by zero; it stays zeros.
2. search(query, vectors, k=2, min_score=0.2)
                                  the k best as a list of (document, score), best first. Leave
                                  out everything below min_score, so that a question that fits
                                  nothing gets an empty list. No loop for the calculation.
3. search_filtered(query, vectors, allowed, k=2, min_score=0.2)
                                  only documents whose department is in the set allowed.
4. recall_at_k(tests, k)          the share of test questions where the right document is
                                  among the first k.

Then:
  1. Print the shape of vectors and of the scores.
  2. Print the best two for "leave question".
  3. The same search, but the user may only see "it" and "finance".
     Why must the filter come BEFORE picking the best k, and not after it? (comment)
  4. Search with np.array([-1.0, 0.0, 0.0]), a question that fits none of the documents.
  5. Print recall_at_k for k=1 and k=3.

Hints:
  - np.linalg.norm(matrix, axis=1, keepdims=True)
  - For the filter, build a mask: np.array([d in allowed for d in departments])
    One way is to set the scores of all others to -np.inf.
  - Turn NumPy numbers into normal ones with float() before you print them.
```

**Expected result**

- The shapes are (5, 3) and (5,).
- The best two for "leave question" are Leave policy and Public holidays. With only "it" and "finance", Travel costs is the only one left, because VPN setup is below the minimum score.
- The question that fits nothing returns an empty list.
- recall@1 is 0.75 and recall@3 is 1.0.

---

## Bonus: Which model is worth it?

**File:** [`bonus.py`](bonus.py) · **Sub-topics:** [16](../16_pandas.md)

Read the log of an assistant, clean it, compare two models, and write a recommendation. The data is in requests.csv.

**The full task**

```text
requests.csv holds the log of an assistant. Each row is one request, checked by a person.
The columns: request_id, created_at, topic, model, input_tokens, output_tokens, seconds,
correct, rating (1 to 5, often empty).

1. load(path) -> DataFrame
     - created_at as a real date
     - remove duplicate request_ids
     - clean up topic: no spaces, lower case
     - DON'T drop rows with missing seconds. Print how many there are.

2. add_cost(df)     a new column cost_inr, from the prices below

3. compare(df)      one row per model: number of requests, accuracy, p50 and p95 of seconds,
                    average rating, number of ratings, average cost per request

4. weak_spots(df)   accuracy AND number of requests for each combination of topic and model,
                    worst first

Then:
  1. Print all the results, rounded.
  2. Cost per CORRECT answer for each model: total cost / number of correct answers.
  3. Calculate a routing rule: the worst topic of the small model goes to the large one, and
     everything else goes to the small one. Estimate accuracy and average cost from the
     groups, weighted by the number of requests per topic.
  4. Write your recommendation in a comment, in 3 sentences, as if for your manager. Say
     also what this data CAN'T prove.

Hints:
  - pd.read_csv(path, parse_dates=["created_at"])
  - .agg(p95=("seconds", lambda s: s.quantile(0.95)))
  - merge with validate="many_to_one" for the prices.
  - Path(__file__).parent / "requests.csv" works from any folder.
```

**Expected result**

- 240 rows are left after the duplicates are removed, and 11 of them have no seconds.
- The accuracy is about 0.94 for large and 0.74 for small.
