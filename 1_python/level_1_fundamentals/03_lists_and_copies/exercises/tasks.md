# Exercises for Topic 03: Lists and copies

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Eval scores | [`ex1.py`](ex1.py) | solved and reviewed |
| Exercise 2 | Keep the last messages | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Predict, then run | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Compare two runs | [`ex4.py`](ex4.py) | to do |
| Bonus | The shared settings bug | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Eval scores

**File:** [`ex1.py`](ex1.py)

Work out the average, the best and the worst score of a list, and count how many are above a limit.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 2: Keep the last messages

**File:** [`ex2.py`](ex2.py)

1. Build a list to_send with the system message and only the last 4 messages of the history.
2. The history itself must not change. Prove it by printing its length before and after.
3. Do it a second time with a history that has only 2 messages. Nothing may crash.

**Hints**

- history[-4:] also works if there are fewer than 4.
- [system] + ... creates a new list.

**You're done when**

- to_send has 5 elements the first time and 3 the second time.

---

## Exercise 3: Predict, then run

**File:** [`ex3.py`](ex3.py)

1. For each of the four blocks, first write in a comment what you expect.
2. Then remove the # in front of the print and compare.
3. For every wrong guess, write one sentence about what really happened.

**Hints**

- Ask yourself each time: how many lists are there, and which names point to them?

**You're done when**

- You can explain all four results without looking at the notes.

---

## Exercise 4: Compare two runs

**File:** [`ex4.py`](ex4.py)

1. Print the average of each run and the difference between them, with a label and 3 decimal places.
2. Print the 2 best scores of each run without changing the original lists.
3. Create a list with all the scores from both runs, sorted from high to low.
4. Remove the single worst value from that list and print the new average.

**Hints**

- sorted(...) leaves the original alone.
- In a list sorted from high to low, the worst value is at the end.

**You're done when**

- run_1 and run_2 are printed at the end and are still in their original order.

---

## Bonus: The shared settings bug

**File:** [`bonus.py`](bonus.py)

1. Three experiments get their settings from the same default. The code below has a bug: all three end up with the same temperature.
2. Explain the reason in a comment.
3. Repair it so that each experiment has its own settings, including its own list of stop words.
4. Show that changing the stop words of one experiment doesn't touch the others.

**Hints**

- .copy() isn't enough here. Look at what's inside the dict.

**You're done when**

- The three temperatures are 0.0, 0.5 and 1.0, and only one experiment has the extra stop word.
