# Exercises for Topic 3: Linked lists and recursion

[All topics](../../README.md)

**Sub-topics:** [7: Linked lists](../07_linked_lists.md) · [8: Recursion](../08_recursion.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | Draw pointers, then write | [7](../07_linked_lists.md) | [`nodes.py`](nodes.py), [`reverse_list.py`](reverse_list.py), [`merge_lists.py`](merge_lists.py), [`reorder_list.py`](reorder_list.py), [`remove_nth.py`](remove_nth.py), [`test_ex1.py`](test_ex1.py) |
| Exercise 2 | A cache with a limit and an expiry time | [7](../07_linked_lists.md) | [`lru_cache.py`](lru_cache.py), [`ttl_cache.py`](ttl_cache.py), [`test_ex2.py`](test_ex2.py) |
| Exercise 3 | Recursion over nested data | [8](../08_recursion.md) | [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) |
| Exercise 4 | Make recursion quick | [8](../08_recursion.md) | [`ex4.py`](ex4.py), [`notes.md`](notes.md) |
| Bonus | The remaining lists | [7](../07_linked_lists.md) | [`linked_list_cycle.py`](linked_list_cycle.py), [`copy_random.py`](copy_random.py), [`add_two_numbers.py`](add_two_numbers.py), [`find_duplicate.py`](find_duplicate.py), [`merge_k.py`](merge_k.py), [`reverse_k_group.py`](reverse_k_group.py) |

---

## Exercise 1: Draw pointers, then write

**File:** [`nodes.py`](nodes.py), [`reverse_list.py`](reverse_list.py), [`merge_lists.py`](merge_lists.py), [`reorder_list.py`](reorder_list.py), [`remove_nth.py`](remove_nth.py), [`test_ex1.py`](test_ex1.py) · **Sub-topics:** [7](../07_linked_lists.md)

Most mistakes with linked lists come from pointers that are lost. A drawing prevents that.

**The full task**

```text
1. nodes.py: class Node, from_list(values), to_list(node) with protection against cycles (an error after 10,000 nodes).
2. Solve Reverse Linked List, Merge Two Sorted Lists, Reorder List, Remove Nth Node From End.
3. Before each one, draw the pointers for three nodes, before and after each step. A photo or text drawing as a comment is enough.
4. Tests for each: empty list, one node, two nodes, odd and even length.
5. Write Reverse Linked List twice: with a loop and with recursion. From which length does the recursive one fail?
```

**Hints**

- A dummy node before the beginning saves nearly all the special cases for the first node.

**Expected result**

- All tests green. The recursive version fails at around 1,000 nodes, the loop never does.

---

## Exercise 2: A cache with a limit and an expiry time

**File:** [`lru_cache.py`](lru_cache.py), [`ttl_cache.py`](ttl_cache.py), [`test_ex2.py`](test_ex2.py) · **Sub-topics:** [7](../07_linked_lists.md)

The most frequently asked design task of this group, and a component that you really need for embeddings.

**The full task**

```text
1. LRUCache(capacity) with get and put, both in O(1): your own doubly linked list plus a dictionary.
2. A second version with collections.OrderedDict in at most 12 lines.
3. Test both against each other with 100,000 random operations.
4. TTLCache: entries additionally expire after ttl seconds. The time comes from outside (parameter now), so that tests don't have to wait.
5. Counters for hits, misses, evictions and expired ones.
6. Simulate 50,000 requests for embeddings with 5,000 texts, of which a few are very frequent. Print the hit rate for capacities of 100, 500, 1,000, 2,000.
```

**Hints**

- Two fixed dummy nodes, one at each end. Then there are no special cases when removing and inserting.
- For the frequent texts: random.choices with weights 1 / rank.

**Expected result**

- Both versions agree in all operations. A small cache already brings a large part of the hits.

---

## Exercise 3: Recursion over nested data

**File:** [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [8](../08_recursion.md)

JSON from tools and models is nested to any depth. Four small functions that you'll keep using.

**The full task**

```text
1. flatten(data): {"a": {"b": [1, 2]}} becomes {"a.b.0": 1, "a.b.1": 2}.
2. unflatten(flat): the way back. unflatten(flatten(x)) == x for 200 random structures without empty containers.
3. redact(data, names): replaces values of secret keys (password, token...) at any depth, without changing the original.
4. diff(old, new): list of (path, old value, new value), also for added and missing ones.
5. Each one with a depth limit of 100 and a clear error above that.
6. Write flatten again without recursion, with your own stack, and test it with a depth of 50,000.
```

**Hints**

- For each function, first answer: what is it for a simple value? That's the base case.
- In unflatten, how do you tell a list from a dictionary with the keys "0", "1"? Write down your decision.

**Expected result**

- All random tests pass. The version with its own stack survives a depth of 50,000.

---

## Exercise 4: Make recursion quick

**File:** [`ex4.py`](ex4.py), [`notes.md`](notes.md) · **Sub-topics:** [8](../08_recursion.md)

The step from slow recursion to dynamic programming, seen with your own numbers.

**The full task**

```text
1. Fibonacci, climbing stairs with 1, 2 or 3 steps, and the number of ways in a grid: each simply recursive.
2. Count the calls with a counter for n = 10, 15, 20, 25 (grid: 5x5 to 10x10).
3. The same with functools.cache. Count again.
4. The same with your own decorator remember, which you write yourself. It has to work with several arguments.
5. Pow(x, n) in O(log n), also for negative n. Count the multiplications for n = 1,000,000.
6. merge_sort for a list, and a test against sorted() with 200 random lists.
7. notes.md: draw the call tree for n = 5, and mark what's calculated several times.
```

**Hints**

- The key of your memory is the tuple of the arguments.

**Expected result**

- From more than 200,000 calls for Fibonacci of 25 to around 50, and in the grid to roughly two per field. Pow needs around 20 to 40 multiplications instead of a million.

---

## Bonus: The remaining lists

**File:** [`linked_list_cycle.py`](linked_list_cycle.py), [`copy_random.py`](copy_random.py), [`add_two_numbers.py`](add_two_numbers.py), [`find_duplicate.py`](find_duplicate.py), [`merge_k.py`](merge_k.py), [`reverse_k_group.py`](reverse_k_group.py) · **Sub-topics:** [7](../07_linked_lists.md)

**The full task**

```text
1. Solve Linked List Cycle, Copy List with Random Pointer, Add Two Numbers and Find the Duplicate Number.
2. Then the two hard ones: Merge k Sorted Lists and Reverse Nodes in k-Group.
3. Merge k Sorted Lists in two ways: with a heap, and by merging in pairs. Compare the time with 100 lists of 1,000 elements each.
4. Explain in a comment why the fast pointer has to meet the slow one in a cycle.
```

**Hints**

- With the cycle: how does the distance between both change with each step?

**Expected result**

- Six solutions with tests. Both ways of merging are O(n log k) and clearly quicker than one after the other.
