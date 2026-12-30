# Exercises for Topic 1: Big-O, arrays and hashing

[All topics](../../README.md)

**Sub-topics:** [1: Solving problems and Big-O](../01_problem_solving_and_big_o.md) · [2: Arrays and hashing](../02_arrays_and_hashing.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | Read off the cost, then measure it | [1](../01_problem_solving_and_big_o.md) | [`ex1.py`](ex1.py), [`timing.md`](timing.md) |
| Exercise 2 | The first nine with a method | [1](../01_problem_solving_and_big_o.md), [2](../02_arrays_and_hashing.md) | [`contains_duplicate.py`](contains_duplicate.py), [`valid_anagram.py`](valid_anagram.py), [`two_sum.py`](two_sum.py), [`group_anagrams.py`](group_anagrams.py), [`top_k_frequent.py`](top_k_frequent.py), [`log.md`](log.md) |
| Exercise 3 | Prefix sums for a cost report | [2](../02_arrays_and_hashing.md) | [`ex3.py`](ex3.py) |
| Exercise 4 | Find duplicates in a document collection | [2](../02_arrays_and_hashing.md) | [`ex4.py`](ex4.py), [`report.md`](report.md) |
| Bonus | Finish the group | [2](../02_arrays_and_hashing.md) | [`product_except_self.py`](product_except_self.py), [`valid_sudoku.py`](valid_sudoku.py), [`encode_decode_strings.py`](encode_decode_strings.py), [`longest_consecutive.py`](longest_consecutive.py), [`hash_map.py`](hash_map.py) |

---

## Exercise 1: Read off the cost, then measure it

**File:** [`ex1.py`](ex1.py), [`timing.md`](timing.md) · **Sub-topics:** [1](../01_problem_solving_and_big_o.md)

Predicting how code behaves with ten times the data is the base for everything that follows.

**The full task**

```text
1. Write six short functions, one for each cost: O(1), O(log n), O(n), O(n log n), O(n^2), O(2^n).
2. In timing.md, write down BEFORE measuring: by which factor does each one get slower if n is doubled?
3. Measure each one with time.perf_counter for four sizes that double each time (small sizes for O(n^2) and O(2^n)).
4. Print a table: size, time, factor compared with the previous size.
5. Compare `x in list` and `x in set` with 100,000 elements and 1,000 lookups.
6. In timing.md: where was your prediction wrong, and why?
```

**Hints**

- Repeat each measurement a few times and take the smallest value. The others contain disturbances from the computer.
- For the lookups, search for values that are not in there. That's the worst case for the list.

**Expected result**

- O(n) roughly doubles, O(n^2) roughly quadruples, O(log n) hardly changes. The set is faster by a factor of hundreds or more.

---

## Exercise 2: The first nine with a method

**File:** [`contains_duplicate.py`](contains_duplicate.py), [`valid_anagram.py`](valid_anagram.py), [`two_sum.py`](two_sum.py), [`group_anagrams.py`](group_anagrams.py), [`top_k_frequent.py`](top_k_frequent.py), [`log.md`](log.md) · **Sub-topics:** [1](../01_problem_solving_and_big_o.md), [2](../02_arrays_and_hashing.md)

Not the number of tasks counts, but that you can say afterwards why the solution works.

**The full task**

```text
Solve in this order: Contains Duplicate, Valid Anagram, Two Sum, Group Anagrams, Top K Frequent Elements.
For each file:
1. At the top as a comment: the task in your own words, two edge cases, the simple solution with its Big-O.
2. The better solution as a function with type hints, and its Big-O for time and memory.
3. At least four asserts: a normal case, an empty or minimal one, duplicates, a special one.
4. A clock with 25 minutes. After 20 without an idea, read the hint in the note, not the solution.
In log.md, one line per task: date, time needed, pattern, what I didn't see, repeat on (in 3 days and in 2 weeks).
```

**Hints**

- With each one, ask: "What do I need to know about the past so that I can decide at the current element?" That's what belongs in the dictionary.

**Expected result**

- Five files, all asserts pass, no solution with two nested loops over all the numbers.

---

## Exercise 3: Prefix sums for a cost report

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [2](../02_arrays_and_hashing.md)

Your team wants to see the token costs for any period, without adding up everything each time.

**The full task**

```text
1. Create 1,000,000 numbers: tokens per minute (random, fixed seed).
2. class UsageReport with: total(start, end) in O(1) after preparation in O(n), end not included.
3. busiest_window(minutes): start and sum of the window with the most tokens.
4. count_periods(target): how many continuous periods have exactly this sum? In O(n), with a dictionary.
5. Compare each method with a simple version (sum of a slice, nested loops) on small data: the same results for 200 random inputs.
6. Measure total() against the simple version on 1,000 random periods.
```

**Hints**

- Let the prefix list begin with a 0. Then total(start, end) is one subtraction without a special case.
- For 4: at each position, how many earlier prefix sums are exactly `current - target`?

**Expected result**

- All 200 comparisons are the same. total() is faster by several powers of ten on long periods.

---

## Exercise 4: Find duplicates in a document collection

**File:** [`ex4.py`](ex4.py), [`report.md`](report.md) · **Sub-topics:** [2](../02_arrays_and_hashing.md)

Before documents go into a RAG index, duplicates have to go. Otherwise the model gets the same passage five times.

**The full task**

```text
1. Create 20,000 texts, of which 2,000 are copies, 1,000 of them with different upper/lower case and spaces.
2. normalize(text) and exact_groups(texts): groups of indexes with the same content, in O(total length), via a hash of the normalised text.
3. shingles(text, k=3): set of all sequences of three words. jaccard(a, b): size of the intersection divided by the union.
4. near_duplicates(texts, threshold): pairs with a similarity of at least 0.8, WITHOUT comparing all the pairs. Use a dictionary from shingle to the documents that contain it.
5. Count how many comparisons this saves compared with all the pairs.
6. report.md: time and number of comparisons, and one case in which your method is slow.
```

**Hints**

- Shingles that occur in very many documents bring nothing, but create many pairs. Skip them from a certain number on.

**Expected result**

- All the planted copies are found, and the number of comparisons is far below n * (n - 1) / 2.

---

## Bonus: Finish the group

**File:** [`product_except_self.py`](product_except_self.py), [`valid_sudoku.py`](valid_sudoku.py), [`encode_decode_strings.py`](encode_decode_strings.py), [`longest_consecutive.py`](longest_consecutive.py), [`hash_map.py`](hash_map.py) · **Sub-topics:** [2](../02_arrays_and_hashing.md)

**The full task**

```text
1. Solve the four remaining tasks of the group: Product of Array Except Self, Valid Sudoku, Encode and Decode Strings, Longest Consecutive Sequence.
2. Build your own hash map without dict: put, get, remove, resizing when it's 75% full.
3. Test it against a real dict with 100,000 random operations.
4. Show what happens if the hash function always returns 1. Measure and explain it in a comment.
```

**Hints**

- For the hash map: a list of lists (buckets) is enough. When growing, every entry has to be placed anew.

**Expected result**

- The own map behaves exactly like dict. With the bad hash function, it becomes slower by orders of magnitude, but not wrong.
