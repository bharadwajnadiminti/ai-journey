# Exercises for Topic 2: Pointers, windows, stacks and search

[All topics](../../README.md)

**Sub-topics:** [3: Two pointers](../03_two_pointers.md) · [4: Sliding window](../04_sliding_window.md) · [5: Stacks](../05_stacks.md) · [6: Binary search](../06_binary_search.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | Pointers, with a proof | [3](../03_two_pointers.md) | [`valid_palindrome.py`](valid_palindrome.py), [`two_sum_ii.py`](two_sum_ii.py), [`three_sum.py`](three_sum.py), [`container_with_most_water.py`](container_with_most_water.py), [`why.md`](why.md) |
| Exercise 2 | A rate limiter and other windows | [4](../04_sliding_window.md) | [`longest_substring.py`](longest_substring.py), [`longest_repeating.py`](longest_repeating.py), [`rate_limiter.py`](rate_limiter.py), [`test_ex2.py`](test_ex2.py) |
| Exercise 3 | Stacks, up to repairing JSON | [5](../05_stacks.md) | [`valid_parentheses.py`](valid_parentheses.py), [`daily_temperatures.py`](daily_temperatures.py), [`repair_json.py`](repair_json.py), [`test_ex3.py`](test_ex3.py) |
| Exercise 4 | Binary search over the answer | [6](../06_binary_search.md) | [`binary_search.py`](binary_search.py), [`koko.py`](koko.py), [`batch_size.py`](batch_size.py), [`first_bad.py`](first_bad.py) |
| Bonus | The hard ones | [3](../03_two_pointers.md), [4](../04_sliding_window.md), [5](../05_stacks.md), [6](../06_binary_search.md) | [`trapping_rain_water.py`](trapping_rain_water.py), [`minimum_window.py`](minimum_window.py), [`largest_rectangle.py`](largest_rectangle.py), [`median_two_arrays.py`](median_two_arrays.py) |

---

## Exercise 1: Pointers, with a proof

**File:** [`valid_palindrome.py`](valid_palindrome.py), [`two_sum_ii.py`](two_sum_ii.py), [`three_sum.py`](three_sum.py), [`container_with_most_water.py`](container_with_most_water.py), [`why.md`](why.md) · **Sub-topics:** [3](../03_two_pointers.md)

With two pointers, the code is short. The difficult question is why you may move this pointer and not the other one.

**The full task**

```text
1. Solve Valid Palindrome, Two Sum II, 3Sum, Container With Most Water. At least four asserts per file.
2. For each one, also write the simple version with nested loops.
3. Compare both with 500 random inputs of up to 30 elements. The results have to be the same.
4. In why.md, two to three sentences per task: which candidates do you rule out when moving, and why can none of them be better?
5. Count the steps of both versions with 2,000 elements and enter them in a table.
```

**Hints**

- With 3Sum, skip duplicates in all three places, and only after sorting.

**Expected result**

- 500 comparisons per task without a difference. why.md contains reasons, not descriptions of the code.

---

## Exercise 2: A rate limiter and other windows

**File:** [`longest_substring.py`](longest_substring.py), [`longest_repeating.py`](longest_repeating.py), [`rate_limiter.py`](rate_limiter.py), [`test_ex2.py`](test_ex2.py) · **Sub-topics:** [4](../04_sliding_window.md)

First two interview tasks, and then the same pattern as a component of a real AI service.

**The full task**

```text
1. Solve Longest Substring Without Repeating Characters and Longest Repeating Character Replacement.
2. class RateLimiter(max_requests, max_tokens, window_seconds) with allow(user, tokens, now) -> bool.
   Both limits apply in the last window_seconds, per user. Old entries are removed. The running total isn't recalculated.
3. retry_after(user, tokens, now): how many seconds until this request would be allowed?
4. Tests: exactly at the limit, one above, exactly at the edge of the window, two users, a single request larger than the limit.
5. Test with 100,000 random requests against a simple version that adds up everything each time.
```

**Hints**

- A deque per user with (time, tokens), plus a running total.
- A single request that's larger than the token limit can never pass. `retry_after` returns `None` for it, so that nobody waits for nothing.

**Expected result**

- All the decisions are the same as in the simple version, and the effort per request is O(1) on average.

---

## Exercise 3: Stacks, up to repairing JSON

**File:** [`valid_parentheses.py`](valid_parentheses.py), [`daily_temperatures.py`](daily_temperatures.py), [`repair_json.py`](repair_json.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [5](../05_stacks.md)

If an answer from the model is cut off, the JSON is broken. With a stack, you often save it.

**The full task**

```text
1. Solve Valid Parentheses and Daily Temperatures.
2. repair(text): completes cut-off JSON, so that json.loads works. Close open brackets and strings in the right order.
3. Brackets inside strings and escaped quotation marks don't count.
4. Remove what can't be completed: a comma at the end, a key without a value, a half `tru` or `nul`.
5. Test: take 20 valid JSON texts, cut each one at EVERY position, and check that repair returns something that json.loads accepts (or a clear error for an empty beginning).
6. Check that nothing is invented: every value in the result was in the original, or is the beginning of one.
```

**Hints**

- Go through character by character with a state: in a string or not, was the last character a backslash?
- At first, only take care of the brackets, then of the special cases that the test shows you.

**Expected result**

- The test over all the cutting positions runs through. That's several hundred to a few thousand cases.

---

## Exercise 4: Binary search over the answer

**File:** [`binary_search.py`](binary_search.py), [`koko.py`](koko.py), [`batch_size.py`](batch_size.py), [`first_bad.py`](first_bad.py) · **Sub-topics:** [6](../06_binary_search.md)

Binary search doesn't only find numbers in lists, but also the best setting.

**The full task**

```text
1. Solve Binary Search, Search in Rotated Sorted Array and Koko Eating Bananas.
2. first_true(low, high, check): the smallest value for which check is true. All further parts use it.
3. batch_size.py: simulate a GPU: fits(batch, length) is true if weights + batch * length * bytes_per_token stays below 24 GB. Find the largest batch for 6 text lengths. Count the calls of fits.
4. first_bad.py: 200 prompt versions, from one unknown version on, the score is worse. Each evaluation costs 2 dollars. Find the version, and print the costs compared with trying all.
5. What happens if the evaluation is noisy and is wrong in 10% of cases? Simulate it 1,000 times, and improve it by measuring several times.
```

**Hints**

- "Largest that fits" is "smallest that doesn't fit" minus 1.

**Expected result**

- At most 8 evaluations instead of 200. With noise, you see clearly how often the simple version finds the wrong one, and what three or five measurements improve.

---

## Bonus: The hard ones

**File:** [`trapping_rain_water.py`](trapping_rain_water.py), [`minimum_window.py`](minimum_window.py), [`largest_rectangle.py`](largest_rectangle.py), [`median_two_arrays.py`](median_two_arrays.py) · **Sub-topics:** [3](../03_two_pointers.md), [4](../04_sliding_window.md), [5](../05_stacks.md), [6](../06_binary_search.md)

**The full task**

```text
One hard task per pattern, one per week at the most:
1. Trapping Rain Water
2. Minimum Window Substring
3. Largest Rectangle in Histogram
4. Median of Two Sorted Arrays
For each one: first a simple version that's certainly right, then the quick one, then compare both with 1,000 random inputs.
Explain each solution aloud in 3 minutes and record yourself.
```

**Hints**

- Draw small examples with 5 to 6 elements on paper before you type.

**Expected result**

- Four solutions with a random comparison without a difference, and for each one a sentence that says what the trick is.
