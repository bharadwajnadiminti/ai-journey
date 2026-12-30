# 3: Two pointers

**[Topic 2: Pointers, windows, stacks and search](../README.md#topic-2-pointers-windows-stacks-and-search)** · **Sub-topic 3 of 16** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [2: Arrays and hashing](../topic_01_arrays_and_hashing/02_arrays_and_hashing.md) · **Next:** [4: Sliding window](04_sliding_window.md)

---

## Overview

Two positions that move through the data, and at each step, one learns something with which many possibilities can be ruled out at once. This way, O(n^2) becomes O(n), without additional memory. In this sub-topic, you learn the three forms: from both ends, in the same direction, and through two lists.

**After this sub-topic you can**

- recognise when two pointers fit
- explain why no solution is skipped
- solve pairs and triples in sorted data
- change lists in place
- merge two sorted lists

**Why an AI Engineer needs it:** merging sorted results, comparing time series, cleaning data without a copy. In interviews, it's the usual next step after hashing.

## 1. From both ends

*A sorted list. Which two numbers add up to the target?*

```text
[1, 3, 4, 6, 8, 11]   target 10
 L               R    1 + 11 = 12, too large -> R to the left
 L           R        1 + 8  = 9,  too small -> L to the right
    L        R        3 + 8  = 11, too large -> R to the left
    L     R           3 + 6  = 9,  too small -> L to the right
       L  R           4 + 6  = 10, found
```

**How to read this diagram**

The list is sorted, and you're looking for two numbers that together make 10. L is on the far left, and R is on the far right.

1. **1 + 11 = 12:** too large. It has to get smaller, so R moves to the left.
2. **1 + 8 = 9:** too small. L moves to the right.
3. **3 + 8 = 11:** too large. R to the left.
4. **3 + 6 = 9:** too small. L to the right.
5. **4 + 6 = 10:** found.

With two loops, you'd have tried up to 15 pairs. Here, 5 were enough. With 10,000 numbers, it's up to 10,000 steps instead of 50 million.

**Why is it permitted to simply move?** If 1 + 11 is too large, then 11 is also too large with every other number, because 1 is the smallest. So 11 can be crossed off completely. Each step rules out one number for good. After at most n steps, it's over.

```python
def pair_with_sum(nums, target):
    left, right = 0, len(nums) - 1
    while left < right:
        total = nums[left] + nums[right]
        if total == target: return [left, right]
        if total < target: left += 1                      # needs a larger number
        else: right -= 1                                  # needs a smaller number
    return []

print(pair_with_sum([1, 3, 4, 6, 8, 11], 10), pair_with_sum([1, 2], 10), pair_with_sum([], 1))

def is_palindrome(text):
    left, right = 0, len(text) - 1
    while left < right:
        if not text[left].isalnum(): left += 1
        elif not text[right].isalnum(): right -= 1
        elif text[left].lower() != text[right].lower(): return False
        else: left += 1; right -= 1
    return True

print(is_palindrome("A man, a plan, a canal: Panama"), is_palindrome("chunk"), is_palindrome(" "))
```

```text
[2, 3] [] []
True False True
```

## 2. Triples

*Find all the triples that add up to 0, without repetitions.*

The trick: hold one fixed, and for the rest, use the pair search from above. Before that, sort. O(n log n) for sorting plus n times O(n) = O(n^2).

```python
def three_sum(nums):
    nums, result = sorted(nums), []
    for i, a in enumerate(nums):
        if a > 0: break                                          # all the others are positive too
        if i > 0 and a == nums[i - 1]: continue                  # same first number: already done
        left, right = i + 1, len(nums) - 1
        while left < right:
            total = a + nums[left] + nums[right]
            if total < 0: left += 1
            elif total > 0: right -= 1
            else:
                result.append([a, nums[left], nums[right]])
                left += 1
                while left < right and nums[left] == nums[left - 1]: left += 1      # skip equal ones
    return result

print(three_sum([-1, 0, 1, 2, -1, -4]), three_sum([0, 0, 0, 0]), three_sum([1, 2]))
```

```text
[[-1, -1, 2], [-1, 0, 1]] [[0, 0, 0]] []
```

Skipping equal ones is where most people stumble. Try it with `[0, 0, 0, 0]`.

```text
sorted: [-4, -1, -1, 0, 1, 2]

          -4  -1  -1   0   1   2
     i =   *   L               R      -4 - 1 + 2 = -3, too small, L goes on ... nothing fits
     i =       *   L           R      -1 - 1 + 2 =  0, found
     i =       *       L   R          -1 + 0 + 1 =  0, found
     i =           *                  -1 again: skip it, otherwise the same triples come twice
```

**How to read this diagram**

You're looking for three numbers that together make 0. The `*` is fixed, and L and R search for the other two to the right of it, just like before.

1. **`*` at -4:** the largest possible sum is -4 + 1 + 2 = -1, and even that is too small. Nothing fits.
2. **`*` at the first -1:** -1 + -1 + 2 is 0. Found. Then L and R both move inwards, and -1 + 0 + 1 is also 0. The second one found.
3. **`*` at the second -1:** the same number as before. You'd find the same triple again, so it's skipped.

The search itself is simple. The hard part of this task is avoiding duplicates. That's why the list is sorted first: equal numbers are then next to each other, and you can recognise them with a look at the neighbour.

One loop for the `*` and one pass inside it, so O(n^2) instead of O(n^3).

## 3. The largest container

*Lines of different heights. Between which two does the most water fit?* The area is the width times the **smaller** height.

```mermaid
flowchart LR
    A["Begin at both ends:<br/>greatest width"] --> B{"Which side<br/>is lower?"}
    B --> C["Move the lower one inwards"]
    C --> B
```

**How to read this diagram**

You have walls of different heights and are looking for the two between which the most water fits. The area is the width times the **lower** of the two.

1. **Begin at both ends.** That's the greatest possible width.
2. **Which side is lower?**
3. **Move the lower one inwards** and calculate again. Then the arrow leads back to the question.
4. **When they meet,** it's over, and the largest area on the way is the answer.

The reason: the lower side limits the water. If I keep it and move the higher one, the width gets smaller, and the height can't rise. So the lower one has already seen its best area, and may go.

```python
def max_water(heights):
    left, right, best = 0, len(heights) - 1, 0
    while left < right:
        best = max(best, (right - left) * min(heights[left], heights[right]))
        if heights[left] < heights[right]: left += 1
        else: right -= 1
    return best

def trapped_rain(heights):
    """How much water stays between the walls? Above each place: the smaller one of the two highest walls, minus the floor."""
    left, right, high_left, high_right, water = 0, len(heights) - 1, 0, 0, 0
    while left < right:
        if heights[left] < heights[right]:                       # on the right, there's surely something higher
            high_left = max(high_left, heights[left]); water += high_left - heights[left]; left += 1
        else:
            high_right = max(high_right, heights[right]); water += high_right - heights[right]; right -= 1
    return water

print(max_water([1, 8, 6, 2, 5, 4, 8, 3, 7]), trapped_rain([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]))
```

```text
49 6
```

## 4. In the same direction: read and write

*Remove duplicates from a sorted list, in place.* One pointer reads everything, the other shows where the next good value goes:

```python
def remove_duplicates(nums):
    write = 0
    for read in range(len(nums)):
        if read == 0 or nums[read] != nums[read - 1]:
            nums[write] = nums[read]; write += 1
    del nums[write:]
    return nums

def move_zeros_to_end(nums):
    write = 0
    for read, x in enumerate(nums):
        if x != 0:
            nums[write], nums[read] = nums[read], nums[write]; write += 1
    return nums

print(remove_duplicates([1, 1, 2, 3, 3, 3, 4]), move_zeros_to_end([0, 1, 0, 3, 12]))
```

```text
[1, 2, 3, 4] [1, 3, 12, 0, 0]
```

O(1) additional memory. `list(dict.fromkeys(nums))` would be shorter, and at work the right thing. "In place" in the task means: this pattern.

A special case is **slow and fast**: one pointer takes one step, the other two. With this, one finds the middle and cycles ([7: Linked lists](../topic_03_linked_lists_and_recursion/07_linked_lists.md)).

```text
remove_duplicates([1, 1, 2, 3, 3, 3, 4])      r = read, w = where the next good one goes

[1, 1, 2, 3, 3, 3, 4]      1 is new, 1 again: skip
    w  r                   2 is new: write it to w
[1, 2, 2, 3, 3, 3, 4]
       w  r                3 is new: write it to w
[1, 2, 3, 3, 3, 3, 4]
          w        r       4 is new: write it to w
[1, 2, 3, 4 | 3, 3, 4]     everything behind w is cut off
```

**How to read this diagram**

All the duplicates should disappear, and that in the same list, without a second one. Two pointers move in the same direction.

1. **`r` reads:** it looks at every number.
2. **`w` writes:** it stands where the next good number goes.
3. **If `r` finds a number it already knows,** only `r` moves on. `w` stays.
4. **If it finds a new one,** it's written to the place of `w`, and `w` moves on by one.

Look at the lines: 2, then 3, then 4 are copied to the front. What's behind them isn't important any more.

5. **In the last line,** everything behind `w` is cut off.

`w` is never ahead of `r`. That's why nothing is overwritten that hasn't been read yet. You use the same pattern for "remove all zeros" or "remove all empty lines". Only the question of what's good changes.

## 5. Through two lists

*Merge two sorted lists.* Always take the smaller of the two front elements:

```python
def merge(a, b):
    i = j = 0; result = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]: result.append(a[i]); i += 1
        else: result.append(b[j]); j += 1
    return result + a[i:] + b[j:]                                # one of the two is empty

def common(a, b):
    i = j = 0; result = []
    while i < len(a) and j < len(b):
        if a[i] == b[j]: result.append(a[i]); i += 1; j += 1
        elif a[i] < b[j]: i += 1
        else: j += 1
    return result

print(merge([1, 4, 9], [2, 3, 10, 11]), common([2, 5, 8, 11], [1, 2, 8, 9, 11]))
```

```text
[1, 2, 3, 4, 9, 10, 11] [2, 8, 11]
```

This is the heart of merge sort, and `common` is what a search engine does when both words of a question have to occur in a document: each word has a sorted list of document numbers.

## 6. Recognising it

| Signal | Form |
|---|---|
| Sorted, pair with a condition | Both ends |
| Not sorted, but the positions aren't asked for | Sort first, then both ends |
| Palindrome, mirror image | Both ends |
| "In place", remove, sort into groups | Read and write |
| Two sorted inputs | One pointer in each |
| Cycle, middle | Slow and fast |

If the **original positions** are asked for and it isn't sorted, hashing is better.

Before you write, ask yourself: **which pointer may I move, and why don't I miss anything?** If you can't answer this, the approach isn't right.

## 7. Practice problems

Five of the NeetCode 150:

| Problem | Level | Hint |
|---|---|---|
| [Valid Palindrome](https://leetcode.com/problems/valid-palindrome/) | Easy | Skip what isn't a letter or number |
| [Two Sum II](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/) | Medium | Too large: right pointer to the left |
| [3Sum](https://leetcode.com/problems/3sum/) | Medium | Hold one fixed, skip equal ones |
| [Container With Most Water](https://leetcode.com/problems/container-with-most-water/) | Medium | The lower side moves |
| [Trapping Rain Water](https://leetcode.com/problems/trapping-rain-water/) | Hard | Highest wall on the left and right |

## How an AI Engineer uses this

Your assistant builds the context out of the best sections. Often, neighbouring pieces of the same document are found: chunk 4, 5 and 7. You'd like to put them together, with their exact position in the text, and without doubled text through the overlap.

```python
def join_sections(sections):
    """[(start, end)] in a document, sorted by start: joins what touches or overlaps."""
    result = []
    for start, end in sorted(sections):
        if result and start <= result[-1][1]: result[-1][1] = max(result[-1][1], end)
        else: result.append([start, end])
    return result

print(join_sections([(1200, 1650), (400, 850), (800, 1250), (3000, 3400)]))
```

```text
[[400, 1650], [3000, 3400]]
```

One pointer reads, the other (`result[-1]`) points at the place that's being written. Three sections of 1,350 characters with doubled passages become one with 1,250 and without. The model reads a continuous text, and you pay less.

And in the evaluation, there are two logs sorted by time: the model calls and the ratings. Both have millions of rows and don't fit into the memory. With one pointer in each, you read both files in one pass, line by line. That's `merge`, only with files.

## Common mistakes

- Using it on unsorted data.
- `left <= right` instead of `left < right`: then one element is used twice.
- An endless loop, because in one branch, neither pointer moves.
- Not skipping equal values in triples.
- Forgetting the rest of the longer list when merging.
- Moving the wrong side with the container.

## Interview questions with answers

**Question 1: Why does the method with two pointers in Two Sum II not skip a solution?**

**Answer:** Because every step can be proved to rule out only impossible pairs. If the sum is too large, then the right number is too large with **every** number that's still left, because the left pointer stands on the smallest of them. So it may be removed. If it's too small, the same applies to the left one. No pair that could be a solution is lost, and because each step removes one number, it's at most n steps.

**Why it matters:** That's the usual follow-up question. Whoever only knows the code by heart gets stuck here.

**Real example:** The same reasoning helps with the container: the lower side has already reached its best area.

**Follow-up:** Does it also work with duplicates? **Answer:** Yes, for one pair. If all pairs are wanted, one has to skip equal ones.

---

**Question 2: Two Sum: hashing or two pointers?**

**Answer:** Unsorted and with positions wanted: hashing, O(n) time and O(n) memory. Already sorted: two pointers, O(n) time and O(1) memory. Unsorted, but memory is tight and only the values count: sort and then two pointers, O(n log n). With triples, two pointers are more comfortable, because one can skip duplicates easily.

**Why it matters:** They'd like to hear that you choose, and why.

**Real example:** For data on a disk that are already sorted, two pointers are ideal: read once from front to back.

**Follow-up:** 4Sum? **Answer:** Two fixed, then two pointers, O(n^3). In general O(n^(k-1)) for k numbers.

### More questions, short answers

1. **What does "in place" mean?** O(1) additional memory, the input is changed.
2. **Complexity of 3Sum?** O(n^2) time, sorting isn't decisive.
3. **How do you find the middle of a list without its length?** Slow and fast pointer.
4. **What's the first thing to check?** Whether it's sorted or may be sorted.

## Quick revision

- Sorted + pair = both ends.
- Each step rules out something for good. Explain why.
- Read and write for "in place".
- One pointer per list when merging.
- `left < right`, move in every branch.

## Quick self-check

1. `[2, 2, 2]` with target 4: what does `pair_with_sum` return?
2. Which side do you move for the container if both are equally high?
3. You're to sort red, white and blue balls in one pass. How many pointers?

<details>
<summary>Answers</summary>

1. `[0, 2]`: the two ends.
2. It doesn't matter. Neither one can take part in a better solution without the other also changing.
3. Three: end of the red ones, current position, beginning of the blue ones.

</details>

## Resources

- [NeetCode: two pointers](https://neetcode.io/roadmap): videos for the five tasks
- [LeetCode: two pointers](https://leetcode.com/tag/two-pointers/): further practice, sorted by level
- [Python: heapq.merge](https://docs.python.org/3/library/heapq.html#heapq.merge): merging sorted streams, ready-made

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Pointers, windows, stacks and search.

**Previous:** [2: Arrays and hashing](../topic_01_arrays_and_hashing/02_arrays_and_hashing.md) · **Next:** [4: Sliding window](04_sliding_window.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_02_pointers_windows_stacks/03_two_pointers.md)*
