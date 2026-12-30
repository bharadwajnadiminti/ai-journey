# Exercises for Topic 4: Trees, tries and heaps

[All topics](../../README.md)

**Sub-topics:** [9: Trees, BFS and DFS](../09_trees.md) · [10: Tries](../10_tries.md) · [11: Heaps](../11_heaps.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | One template, seven tasks | [9](../09_trees.md) | [`tree.py`](tree.py), [`depth_tasks.py`](depth_tasks.py), [`test_ex1.py`](test_ex1.py) |
| Exercise 2 | Levels and search trees | [9](../09_trees.md) | [`level_order.py`](level_order.py), [`right_side_view.py`](right_side_view.py), [`validate_bst.py`](validate_bst.py), [`kth_smallest.py`](kth_smallest.py), [`lowest_common_ancestor.py`](lowest_common_ancestor.py), [`bst_report.md`](bst_report.md) |
| Exercise 3 | Autocomplete for a chat | [10](../10_tries.md), [11](../11_heaps.md) | [`trie.py`](trie.py), [`suggest.py`](suggest.py), [`tokenizer.py`](tokenizer.py), [`test_ex3.py`](test_ex3.py) |
| Exercise 4 | A queue for LLM jobs | [11](../11_heaps.md) | [`job_queue.py`](job_queue.py), [`simulate.py`](simulate.py), [`median.py`](median.py), [`heap_tasks.py`](heap_tasks.py), [`test_ex4.py`](test_ex4.py) |
| Bonus | Hard trees | [9](../09_trees.md), [10](../10_tries.md), [11](../11_heaps.md) | [`max_path_sum.py`](max_path_sum.py), [`serialize.py`](serialize.py), [`build_tree.py`](build_tree.py), [`word_search_ii.py`](word_search_ii.py), [`design_twitter.py`](design_twitter.py) |

---

## Exercise 1: One template, seven tasks

**File:** [`tree.py`](tree.py), [`depth_tasks.py`](depth_tasks.py), [`test_ex1.py`](test_ex1.py) · **Sub-topics:** [9](../09_trees.md)

Most tree tasks are the same function with a different middle line. This exercise shows it.

**The full task**

```text
1. tree.py: class Node, build(values) from a list in levels with None, show(node) as text.
2. Solve in depth_tasks.py, one below the other: Maximum Depth, Invert, Same Tree, Subtree of Another Tree, Balanced, Diameter, Count Good Nodes.
3. For each one, a comment: what comes from below, what goes down, what do I do with it at the node?
4. Tests with an empty tree, one node, a chain of 5, and the example of the task.
5. For Balanced: first the simple version that recalculates the depth, then the one with a single pass. Count the visits for a perfect tree with 1,023 nodes. (With a chain, the simple version stops at the root already.)
```

**Hints**

- If the answer isn't what goes up, remember it outside, or return two values.

**Expected result**

- Seven solutions of 3 to 8 lines each. With Balanced, the number of visits sinks from around n log n to n: roughly 9,000 to 1,000.

---

## Exercise 2: Levels and search trees

**File:** [`level_order.py`](level_order.py), [`right_side_view.py`](right_side_view.py), [`validate_bst.py`](validate_bst.py), [`kth_smallest.py`](kth_smallest.py), [`lowest_common_ancestor.py`](lowest_common_ancestor.py), [`bst_report.md`](bst_report.md) · **Sub-topics:** [9](../09_trees.md)

BFS with a queue, and the order that's hidden in a search tree.

**The full task**

```text
1. Solve Level Order Traversal, Right Side View, Validate Binary Search Tree, Kth Smallest Element, Lowest Common Ancestor of a BST.
2. For Validate BST, find a tree in which the simple check "left child < node < right child" says yes, although it's wrong. As a test.
3. Insert 10,000 numbers into a search tree: once shuffled, once sorted. Compare the depths (insert with a loop, not with recursion).
4. bst_report.md: both depths, what they mean for the search, and what databases do against it.
```

**Hints**

- For Validate: give the permitted limits downwards.

**Expected result**

- Shuffled, the depth is around 30, sorted 10,000. In the report, the word "balanced" and the connection to the B-tree index appear.

---

## Exercise 3: Autocomplete for a chat

**File:** [`trie.py`](trie.py), [`suggest.py`](suggest.py), [`tokenizer.py`](tokenizer.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [10](../10_tries.md), [11](../11_heaps.md)

While somebody is typing, the five most frequent earlier questions appear.

**The full task**

```text
1. trie.py: insert, search, starts_with, delete (remove nodes that nobody needs any more), and len(trie) for the number of nodes.
2. suggest(prefix, k=5): the most frequent questions with this beginning. Test data: 50,000 questions with frequencies, made with a program.
3. Two versions: search below the prefix each time and take the top k with a heap; or remember the top 5 in each node. Measure time and memory (tracemalloc).
4. When a question is asked again, the frequency rises. Which version makes this easier? Answer as a comment.
5. tokenizer.py: longest match: from a vocabulary of 2,000 parts, cut up a text by always taking the longest matching part. With the trie.
6. Compare both with a simple version over all the questions: the same results for 200 prefixes.
```

**Hints**

- With equal frequency, sort alphabetically. Otherwise the comparison fails at random places.

**Expected result**

- Remembered suggestions are quicker with short prefixes and need more memory. You can name both numbers.

---

## Exercise 4: A queue for LLM jobs

**File:** [`job_queue.py`](job_queue.py), [`simulate.py`](simulate.py), [`median.py`](median.py), [`heap_tasks.py`](heap_tasks.py), [`test_ex4.py`](test_ex4.py) · **Sub-topics:** [11](../11_heaps.md)

Task Scheduler as a real component: important jobs first, but none waits forever.

**The full task**

```text
1. Solve Kth Largest Element and Last Stone Weight in heap_tasks.py, and Find Median from Data Stream in median.py.
2. class JobQueue: add(job, priority, now), next(now), cancel(job). Equal priority: in the order of arrival.
3. Ageing: every 60 seconds of waiting improves the priority by one level.
4. simulate.py: 5,000 jobs with random arrivals and durations, 4 workers. Print the median, p95 and maximum of the waiting time per priority, with and without ageing.
5. The current median of the waiting time comes from your median class.
6. Tests: order, cancelling, a tie, an empty queue, ageing overtakes.
```

**Hints**

- A heap entry as a tuple (priority, number, job). The number prevents Python from comparing jobs.
- For ageing, you don't need to re-sort: priority * 60 + arrival time orders in exactly the same way at any time.
- Cancelling: only mark it, and skip it when taking out.

**Expected result**

- Without ageing, the maximum of the lowest priority explodes. With it, it's limited, and the important jobs only wait slightly longer.

---

## Bonus: Hard trees

**File:** [`max_path_sum.py`](max_path_sum.py), [`serialize.py`](serialize.py), [`build_tree.py`](build_tree.py), [`word_search_ii.py`](word_search_ii.py), [`design_twitter.py`](design_twitter.py) · **Sub-topics:** [9](../09_trees.md), [10](../10_tries.md), [11](../11_heaps.md)

**The full task**

```text
1. Solve Construct Binary Tree from Preorder and Inorder, Serialize and Deserialize, Binary Tree Maximum Path Sum.
2. Then Word Search II with a trie, and Design Twitter with heapq.merge or a heap.
3. serialize: test the way there and back with 500 random trees.
4. Word Search II: count the visited fields with the trie and with a single search per word.
```

**Hints**

- Maximum Path Sum: what goes up may only have one branch. The answer at the node may have two.

**Expected result**

- All five with tests, and a number that shows what the trie saves.
