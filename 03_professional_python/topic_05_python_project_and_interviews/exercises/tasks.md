# Exercises for Topic 5: Project and interviews

[All topics](../../README.md)

**Sub-topics:** [17: Mini project: an evaluation tool](../17_mini_project.md) · [18: Python interview preparation](../18_interview_prep.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | Words with the same letters | [18](../18_interview_prep.md) | [`ex1.py`](ex1.py) |
| Exercise 2 | Merge time ranges | [18](../18_interview_prep.md) | [`ex2.py`](ex2.py) |
| Exercise 3 | Trim a chat history | [18](../18_interview_prep.md) | [`ex3.py`](ex3.py) |
| Exercise 4 | Flatten a nested dict | [18](../18_interview_prep.md) | [`ex4.py`](ex4.py) |
| Bonus | Count valid lines | [18](../18_interview_prep.md) | [`bonus.py`](bonus.py) |

---

## Exercise 1: Words with the same letters

**File:** [`ex1.py`](ex1.py) · **Sub-topics:** [18](../18_interview_prep.md)

1. Group the words that consist of the same letters.
2. Say the time complexity and the memory you need in a comment.
3. Set a timer for 20 minutes, and talk out loud while you write.

**Hints**

- What's the same for "eat" and "tea" if you sort the letters?

**Expected result**

- The two asserts pass.

---

## Exercise 2: Merge time ranges

**File:** [`ex2.py`](ex2.py) · **Sub-topics:** [18](../18_interview_prep.md)

1. Merge the ranges that overlap. Ranges that only touch each other, such as [1, 3] and [3, 5], are merged too.
2. The input isn't sorted, and it must not be changed.
3. Write at least 3 more cases of your own.

**Hints**

- After sorting by the start, you only have to compare with the last range in the result.

**Expected result**

- All the asserts pass, and you can say why it's O(n log n).

---

## Exercise 3: Trim a chat history

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [18](../18_interview_prep.md)

1. Return the history so that it fits within max_tokens. The system message always stays, and then as many of the newest messages as possible.
2. One token is 4 characters, rounded up per message.
3. The order stays the same, and the input isn't changed.
4. What should happen if even the system message is too long? Decide, and write it into the docstring.

**Hints**

- Go through the messages from the back, and stop at the first one that doesn't fit.

**Expected result**

- With 7 tokens, the system message and the last two messages are left.

---

## Exercise 4: Flatten a nested dict

**File:** [`ex4.py`](ex4.py) · **Sub-topics:** [18](../18_interview_prep.md)

1. Turn nested keys into one key with dots.
2. Lists stay as they are. An empty dict inside stays as an empty dict.
3. Write the opposite as well: unflatten.
4. Show that unflatten(flatten(d)) == d.

**Hints**

- A function may call itself. Pass on the path so far as an argument.

**Expected result**

- All the asserts pass, also with three levels.

---

## Bonus: Count valid lines

**File:** [`bonus.py`](bonus.py) · **Sub-topics:** [18](../18_interview_prep.md)

1. Return the number of valid and broken lines of a JSONL file, without loading it completely.
2. Empty lines count as neither.
3. Extend it: also return the numbers of the first 5 broken lines.
4. Write a test that creates a file with 100,000 lines, and show with tracemalloc that the memory needed stays small.

**Hints**

- for line in file reads one line at a time.
- enumerate(file, start=1) gives you the line numbers.

**Expected result**

- The memory needed stays below 1 MB.
