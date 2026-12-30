# Exercises for Topic 6: Dynamic programming and greedy

[All topics](../../README.md)

**Sub-topics:** [14: Dynamic programming](../14_dynamic_programming.md) · [15: Greedy and intervals](../15_greedy_and_intervals.md) · [16: Math and bit manipulation](../16_math_and_bits.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | From the sentence to the table | [14](../14_dynamic_programming.md) | [`climbing.py`](climbing.py), [`house_robber.py`](house_robber.py), [`coin_change.py`](coin_change.py), [`word_break.py`](word_break.py), [`lis.py`](lis.py), [`sentences.md`](sentences.md) |
| Exercise 2 | Edit distance for speech recognition | [14](../14_dynamic_programming.md) | [`edit_distance.py`](edit_distance.py), [`wer.py`](wer.py), [`spelling.py`](spelling.py), [`test_ex2.py`](test_ex2.py) |
| Exercise 3 | Intervals for an appointment agent | [15](../15_greedy_and_intervals.md) | [`intervals.py`](intervals.py), [`calendar_tools.py`](calendar_tools.py), [`test_ex3.py`](test_ex3.py) |
| Exercise 4 | The most useful context for a budget | [14](../14_dynamic_programming.md), [15](../15_greedy_and_intervals.md), [12](../../topic_05_backtracking_and_graphs/12_backtracking.md) | [`pack.py`](pack.py), [`compare.py`](compare.py), [`report.md`](report.md) |
| Bonus | Bits, and the last tasks | [16](../16_math_and_bits.md), [14](../14_dynamic_programming.md) | [`single_number.py`](single_number.py), [`counting_bits.py`](counting_bits.py), [`sum_of_two_integers.py`](sum_of_two_integers.py), [`rotate_image.py`](rotate_image.py), [`hamming_search.py`](hamming_search.py), [`burst_balloons.py`](burst_balloons.py), [`progress.md`](progress.md) |

---

## Exercise 1: From the sentence to the table

**File:** [`climbing.py`](climbing.py), [`house_robber.py`](house_robber.py), [`coin_change.py`](coin_change.py), [`word_break.py`](word_break.py), [`lis.py`](lis.py), [`sentences.md`](sentences.md) · **Sub-topics:** [14](../14_dynamic_programming.md)

First the sentence, then the code. Whoever turns this round gets stuck.

**The full task**

```text
1. For each task, FIRST in sentences.md: what does f(i) mean? What's the last decision? What's the beginning?
2. Then solve: Climbing Stairs, Min Cost Climbing Stairs, House Robber, House Robber II, Coin Change, Decode Ways, Word Break, Longest Increasing Subsequence.
3. Three versions each for House Robber and Coin Change: recursion with cache, table, and (House Robber) with two variables.
4. The three versions agree with 300 random inputs.
5. For Coin Change, also return WHICH coins are used.
6. Find an amount and a set of coins with which greedy needs at least twice as many coins.
```

**Hints**

- For the coins themselves: for each amount, remember the last coin, and go backwards.

**Expected result**

- Eight sentences that somebody else can understand without the code, and a counterexample for greedy.

---

## Exercise 2: Edit distance for speech recognition

**File:** [`edit_distance.py`](edit_distance.py), [`wer.py`](wer.py), [`spelling.py`](spelling.py), [`test_ex2.py`](test_ex2.py) · **Sub-topics:** [14](../14_dynamic_programming.md)

A table with two dimensions, and three uses for it.

**The full task**

```text
1. Solve Longest Common Subsequence, Unique Paths and Edit Distance.
2. Fill in the table for "cat" and "cart" by hand first. Then let your code print it.
3. operations(a, b): the list of changes, for example [("keep", "c"), ("insert", "r")...]. Applied to a, it has to give b.
4. wer.py: word error rate with separate numbers for replaced, missing and additional words, over 10 pairs of sentences that you write yourself.
5. spelling.py: for a wrongly typed product name, the 3 nearest from 5,000 names. Stop early as soon as a distance can no longer get below the current third best.
6. Measure what stopping early saves.
```

**Hints**

- For the changes, you need the whole table: from the bottom right back to the top left.
- Stopping early: if the smallest value of a row is already above the limit, it doesn't get any better.

**Expected result**

- operations is right for 300 random pairs. Stopping early gives the same names in clearly less time.

---

## Exercise 3: Intervals for an appointment agent

**File:** [`intervals.py`](intervals.py), [`calendar_tools.py`](calendar_tools.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [15](../15_greedy_and_intervals.md)

The model decides what's wanted. Your code calculates with times.

**The full task**

```text
1. Solve Merge Intervals, Insert Interval, Non-overlapping Intervals, Meeting Rooms I and II.
2. calendar_tools.py: busy(person, day), free_slots(people, day, minutes), book(person, start, end) with a check for overlaps.
3. free_slots only offers working hours of 9 to 18 and leaves out the time between 13 and 14.
4. Two people in different time zones (zoneinfo). Store everything in UTC, convert only for display.
5. Describe the three functions as tools for a model: name, description, JSON schema.
6. Tests: touching appointments, an appointment across midnight, no free time, one person completely free.
```

**Hints**

- Free gaps: merge all the busy times, then take the spaces in between. Working hours and breaks can be entered as busy times too.
- If `ZoneInfo` doesn't know the time zones on Windows: `pip install tzdata`.

**Expected result**

- All tests green. Double booking is impossible, even if the "model" asks for it.

---

## Exercise 4: The most useful context for a budget

**File:** [`pack.py`](pack.py), [`compare.py`](compare.py), [`report.md`](report.md) · **Sub-topics:** [14](../14_dynamic_programming.md), [15](../15_greedy_and_intervals.md), [12](../../topic_05_backtracking_and_graphs/12_backtracking.md)

Three ways to solve the same real task, with numbers for the decision.

**The full task**

```text
1. Given: sections with a score and a number of tokens, and a budget. Look for the selection with the highest total score.
2. greedy_score (best first), greedy_density (score per token first), dp (knapsack in steps of 50 tokens), exact (backtracking with a bound).
3. 200 random cases with 20 sections each: how far away from the best is each method, on average and in the worst case?
4. Measure the time with 20, 200 and 2,000 sections. Which methods drop out?
5. In reality, two sections often say the same. Add a deduction for similarity (each section has a topic, the second one of a topic only counts half). Which method can be adapted most easily?
6. report.md: a recommendation for a RAG system in five sentences.
```

**Hints**

- When rounding to steps of 50 tokens, always round up. Otherwise the budget is exceeded.

**Expected result**

- Greedy by density is close to the best on average and extremely quick. The report says honestly when the exact solution is worthwhile.

---

## Bonus: Bits, and the last tasks

**File:** [`single_number.py`](single_number.py), [`counting_bits.py`](counting_bits.py), [`sum_of_two_integers.py`](sum_of_two_integers.py), [`rotate_image.py`](rotate_image.py), [`hamming_search.py`](hamming_search.py), [`burst_balloons.py`](burst_balloons.py), [`progress.md`](progress.md) · **Sub-topics:** [16](../16_math_and_bits.md), [14](../14_dynamic_programming.md)

**The full task**

```text
1. Solve Single Number, Counting Bits, Sum of Two Integers, Rotate Image, Spiral Matrix.
2. hamming_search.py: 100,000 vectors as bits, search by Hamming distance, then calculate the best 100 exactly. Recall@10, time and memory compared with the exact search.
3. Burst Balloons with the question "which one bursts last?". Write down the sentence first.
4. progress.md: list all 150 tasks in groups. For each one: solved alone, solved with a hint, still open, date of the repetition.
5. Choose 10 random tasks from it and solve them without looking at the group. Can you recognise the pattern within 5 minutes?
```

**Hints**

- For the last part: in the interview, nobody tells you the pattern. Mixed practice is what counts at the end.

**Expected result**

- You recognise at least 8 of 10 patterns, and progress.md shows you honestly where to continue.
