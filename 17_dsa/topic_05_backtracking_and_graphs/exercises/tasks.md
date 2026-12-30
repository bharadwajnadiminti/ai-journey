# Exercises for Topic 5: Backtracking and graphs

[All topics](../../README.md)

**Sub-topics:** [12: Backtracking](../12_backtracking.md) · [13: Graphs](../13_graphs.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | Backtracking with a counter | [12](../12_backtracking.md) | [`subsets.py`](subsets.py), [`permutations.py`](permutations.py), [`combination_sum.py`](combination_sum.py), [`palindrome_partitioning.py`](palindrome_partitioning.py), [`counts.md`](counts.md) |
| Exercise 2 | Islands and other grids | [13](../13_graphs.md) | [`number_of_islands.py`](number_of_islands.py), [`rotting_oranges.py`](rotting_oranges.py), [`pacific_atlantic.py`](pacific_atlantic.py), [`surrounded_regions.py`](surrounded_regions.py), [`grid.py`](grid.py), [`test_ex2.py`](test_ex2.py) |
| Exercise 3 | A pipeline that knows its order | [13](../13_graphs.md) | [`pipeline.py`](pipeline.py), [`test_ex3.py`](test_ex3.py), [`course_schedule.py`](course_schedule.py) |
| Exercise 4 | Cheapest route through data centres | [13](../13_graphs.md) | [`dijkstra.py`](dijkstra.py), [`routes.py`](routes.py), [`flights.py`](flights.py), [`test_ex4.py`](test_ex4.py) |
| Bonus | Queens, words and an unknown alphabet | [12](../12_backtracking.md), [13](../13_graphs.md) | [`n_queens.py`](n_queens.py), [`word_search.py`](word_search.py), [`word_ladder.py`](word_ladder.py), [`alien_dictionary.py`](alien_dictionary.py), [`hnsw_mini.py`](hnsw_mini.py) |

---

## Exercise 1: Backtracking with a counter

**File:** [`subsets.py`](subsets.py), [`permutations.py`](permutations.py), [`combination_sum.py`](combination_sum.py), [`palindrome_partitioning.py`](palindrome_partitioning.py), [`counts.md`](counts.md) · **Sub-topics:** [12](../12_backtracking.md)

Choose, continue, take back. Four tasks with the same skeleton, and a look at what cutting off brings.

**The full task**

```text
1. Solve Subsets, Subsets II, Permutations, Combination Sum, Combination Sum II, Palindrome Partitioning.
2. Each with the same skeleton. Mark the three places (choose, continue, take back) with a comment.
3. Compare subsets and permutations with itertools (same results, after sorting).
4. For Combination Sum: count the calls with and without cutting off early (sorted numbers, break).
5. counts.md: table with inputs of 5, 10 and 15 numbers. How much does cutting off save?
```

**Hints**

- If all your results are the same or empty: you forgot to copy the path.
- Duplicates: skip the same number on the same level, not further down.

**Expected result**

- Correct results without duplicates, and a table that shows that the advantage grows with the size.

---

## Exercise 2: Islands and other grids

**File:** [`number_of_islands.py`](number_of_islands.py), [`rotting_oranges.py`](rotting_oranges.py), [`pacific_atlantic.py`](pacific_atlantic.py), [`surrounded_regions.py`](surrounded_regions.py), [`grid.py`](grid.py), [`test_ex2.py`](test_ex2.py) · **Sub-topics:** [13](../13_graphs.md)

A grid is a graph without edges written down.

**The full task**

```text
1. grid.py: neighbours(r, c, rows, cols) as a generator. All the solutions use it.
2. Solve Number of Islands, Max Area of Island, Rotting Oranges, Walls and Gates, Pacific Atlantic Water Flow, Surrounded Regions.
3. None of them changes the input. Test it.
4. Number of Islands with DFS, BFS and union-find: the same result with 300 random grids.
5. A grid of 1,000 x 1,000 that's all land: which version survives it? What happens with recursion?
```

**Hints**

- Pacific Atlantic and Surrounded Regions: start from the edge.

**Expected result**

- The recursive DFS fails with the large grid, those with a stack or queue don't.

---

## Exercise 3: A pipeline that knows its order

**File:** [`pipeline.py`](pipeline.py), [`test_ex3.py`](test_ex3.py), [`course_schedule.py`](course_schedule.py) · **Sub-topics:** [13](../13_graphs.md)

Topological sorting as you'd need it for an evaluation or an indexing run.

**The full task**

```text
1. Solve Course Schedule and Course Schedule II.
2. class Pipeline: step(name, needs, seconds, work). Errors: unknown name, cycle. With a cycle, name the steps involved in order.
3. plan(): the steps in groups that may run at the same time.
4. run(): really runs with asyncio (without work, sleep is the stand-in), each step starts as soon as its last prerequisite is finished, at most 3 at the same time.
5. If a step fails, the ones that depend on it are skipped, the others continue. At the end, a report.
6. critical_path(): the longest chain of durations. With an unlimited number of workers, it can't get faster than that.
7. Example with 14 steps. Compare: one after the other, 3 at the same time, critical path.
```

**Hints**

- For the cycle: from any step that's left over, keep going to a prerequisite that's also left over, until one repeats.
- For the longest chain: go through in topological order and remember the latest end time of the prerequisites.

**Expected result**

- The measured time lies between the critical path and the sum of all the durations. A failed step doesn't stop the independent ones.

---

## Exercise 4: Cheapest route through data centres

**File:** [`dijkstra.py`](dijkstra.py), [`routes.py`](routes.py), [`flights.py`](flights.py), [`test_ex4.py`](test_ex4.py) · **Sub-topics:** [13](../13_graphs.md)

Weighted graphs: latency, price, reliability.

**The full task**

```text
1. Solve Network Delay Time and Cheapest Flights Within K Stops.
2. routes.py: LINKS with 12 data centres and the latencies between them. route(links, start, goal) returns the time AND the way.
3. route(..., avoid={...}): the same if some data centres have failed.
4. Most reliable way: each connection has a probability of working. The largest product instead of the smallest sum.
5. Cheapest network that connects all 12: Kruskal with your own union-find.
6. Test Dijkstra against Bellman-Ford on 300 random graphs.
7. Build a small example with a negative weight in which Dijkstra returns something wrong.
```

**Hints**

- For the way: for each node, remember where the cheapest one came from, and go back from the goal.
- Product into sum: -log(p) turns the largest product into the smallest sum.

**Expected result**

- 300 comparisons without a difference, and one counterexample that you can explain on paper.

---

## Bonus: Queens, words and an unknown alphabet

**File:** [`n_queens.py`](n_queens.py), [`word_search.py`](word_search.py), [`word_ladder.py`](word_ladder.py), [`alien_dictionary.py`](alien_dictionary.py), [`hnsw_mini.py`](hnsw_mini.py) · **Sub-topics:** [12](../12_backtracking.md), [13](../13_graphs.md)

**The full task**

```text
1. Solve N-Queens, Word Search, Word Ladder and Alien Dictionary.
2. Word Ladder from both ends at once: count the visited words compared with the simple BFS.
3. hnsw_mini.py: take the search from the note and build an insert(vector) for it that connects each new vector with its nearest ones.
4. Measure recall@10 and the visited vectors for 5 values of width with 5,000 vectors.
```

**Hints**

- Alien Dictionary: "abc" before "ab" is a contradiction, not an edge.

**Expected result**

- A table in which recall and effort rise together with width. That's exactly the dial that every vector database has.
