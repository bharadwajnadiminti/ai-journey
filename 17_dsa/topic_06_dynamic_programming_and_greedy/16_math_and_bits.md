# 16: Math and bit manipulation

**[Topic 6: Dynamic programming and greedy](../README.md#topic-6-dynamic-programming-and-greedy)** · **Sub-topic 16 of 16** · [All topics](../README.md) · [Exercises for Topic 6](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [15: Greedy and intervals](15_greedy_and_intervals.md)

---

## Overview

A small group of tasks for which you don't need data structures, but the right view of numbers: remainders, digits, matrices, and the individual bits. They're short, and with a few tricks, quickly learned. Some of these tricks, for example the bit mask, are in the middle of AI infrastructure.

**After this sub-topic you can**

- use remainders and digits
- rotate and walk through matrices in place
- explain and use AND, OR, XOR and shifting
- find a single number with XOR
- use bit masks for sets

**Why an AI Engineer needs it:** permission flags, 1-bit embeddings with the Hamming distance, attention masks, hash partitions, quantization. In interviews, these tasks are more rare, but they're quick points.

## 1. Digits and remainders

`n % 10` is the last digit, `n // 10` cuts it off.

```python
def is_happy(n):
    """Replace the number by the sum of the squares of its digits. Does it end at 1?"""
    seen = set()
    while n != 1 and n not in seen:
        seen.add(n); n = sum(int(d) ** 2 for d in str(n))
    return n == 1

def plus_one(digits):
    for i in range(len(digits) - 1, -1, -1):
        if digits[i] < 9: digits[i] += 1; return digits
        digits[i] = 0                                      # 9 becomes 0, carry over
    return [1, *digits]

def multiply(a, b):
    """Two numbers as text, as at school, without int(a) * int(b)."""
    result = [0] * (len(a) + len(b))
    for i in range(len(a) - 1, -1, -1):
        for j in range(len(b) - 1, -1, -1):
            total = result[i + j + 1] + int(a[i]) * int(b[j])
            result[i + j + 1] = total % 10; result[i + j] += total // 10
    return "".join(map(str, result)).lstrip("0") or "0"

print(is_happy(19), is_happy(2), plus_one([1, 9, 9]), plus_one([9, 9]), multiply("123", "456"))
```

```text
True False [2, 0, 0] [1, 0, 0] 56088
```

"Does it repeat itself?" with a set: the pattern from hashing.

**Remainders in everyday life:** `i % n` runs round in a circle (round robin). `hash(key) % n` distributes across n partitions. In Python, `-1 % 5` is 4. In Java or C, it's -1.

**The greatest common divisor:** `gcd(a, b) = gcd(b, a % b)`, until b is 0. And the power in O(log n) is in [8](../topic_03_linked_lists_and_recursion/08_recursion.md#5-divide-and-conquer).

## 2. Matrices

*Rotate by 90 degrees, in place.* Two simple steps instead of one complicated one: mirror along the diagonal, and then turn each row round.

```python
def rotate(m):
    n = len(m)
    for r in range(n):
        for c in range(r + 1, n): m[r][c], m[c][r] = m[c][r], m[r][c]
    for row in m: row.reverse()
    return m

def spiral(m):
    result = []
    while m:
        result += m.pop(0)                                 # take off the top row
        m = [list(row) for row in zip(*m)][::-1]           # turn the rest to the left
    return result

def zero_rows_and_columns(m):
    rows = {r for r, row in enumerate(m) if 0 in row}
    cols = {c for c in range(len(m[0])) if any(row[c] == 0 for row in m)}
    return [[0 if r in rows or c in cols else x for c, x in enumerate(row)] for r, row in enumerate(m)]

print(rotate([[1, 2, 3], [4, 5, 6], [7, 8, 9]]), spiral([[1, 2, 3], [4, 5, 6], [7, 8, 9]]), zero_rows_and_columns([[1, 1, 1], [1, 0, 1], [1, 1, 1]]))
```

```text
[[7, 4, 1], [8, 5, 2], [9, 6, 3]] [1, 2, 3, 6, 9, 8, 7, 4, 5] [[1, 0, 1], [0, 0, 0], [1, 0, 1]]
```

`zip(*m)` swaps rows and columns: a Python idiom that you should know. With `zero_rows_and_columns`: first **find** all the zeros, then write. Whoever does both at once meets their own zeros.

```text
1 2 3                          1 4 7                       7 4 1
4 5 6    mirror along the      2 5 8    turn each row      8 5 2
7 8 9    diagonal              3 6 9    round              9 6 3
```

**How to read this diagram**

You want to turn a table by 90 degrees to the right. Instead of calculating where every number goes, you do two simple steps.

1. **Mirror along the diagonal** from the top left to the bottom right: rows become columns. The first row 1 2 3 is now the first column.
2. **Turn each row round:** 1 4 7 becomes 7 4 1.

Check one corner: the 1 was at the top left. After turning to the right, it has to be at the top right. That's where it is.

If you want to turn it to the **left**, turn each row round first and then mirror.

In an interview, take a small table with 3 times 3 numbers and do both steps on paper. This is quicker and safer than formulas with `n - 1 - i`.

## 3. Bits: the basics

Numbers consist of bits. 13 is `1101`: 8 + 4 + 1.

| Operation | Rule per bit | For |
|---|---|---|
| `a & b` (AND) | 1 if both are | Test, delete |
| `a \| b` (OR) | 1 if at least one is | Set |
| `a ^ b` (XOR) | 1 if they're different | Compare, switch over |
| `a << k` | Shift to the left, x 2 to the power of k | Position k |
| `a >> k` | Shift to the right, // 2 to the power of k | Read bit k |

```python
a, b = 13, 11
for name, v in (("a", a), ("b", b), ("a & b", a & b), ("a | b", a | b), ("a ^ b", a ^ b), ("a << 1", a << 1), ("a >> 2", a >> 2)):
    print(f"{name:7} {v:3}  {v:06b}")
print("bit 2 of a:", a >> 2 & 1, "| set bit 1:", a | 1 << 1, "| delete bit 0:", a & ~1, "| even?", a & 1 == 0)
```

```text
a        13  001101
b        11  001011
a & b     9  001001
a | b    15  001111
a ^ b     6  000110
a << 1   26  011010
a >> 2    3  000011
bit 2 of a: 1 | set bit 1: 15 | delete bit 0: 12 | even? False
```

Two tricks that keep coming up:

- `n & (n - 1)` **deletes the lowest 1**. So `n & (n - 1) == 0` means: a power of two (for n > 0).
- `n & -n` leaves **only** the lowest 1.

## 4. XOR

Three properties: `x ^ x = 0`, `x ^ 0 = x`, and the order doesn't matter. So pairs cancel each other out:

```python
from functools import reduce
from operator import xor

def single(nums): return reduce(xor, nums)                                     # all twice, except one
def missing(nums): return reduce(xor, nums, 0) ^ reduce(xor, range(len(nums) + 1))      # from 0 to n, one is missing

print(single([4, 1, 2, 1, 2]), missing([3, 0, 1]), "| or with Gauss:", 3 * 4 // 2 - sum([3, 0, 1]))
```

```text
4 2 | or with Gauss: 2
```

O(n) time and O(1) memory, where a set would need O(n).

```text
4 ^ 1 ^ 2 ^ 1 ^ 2
4 ^ (1 ^ 1) ^ (2 ^ 2)        change the order, put the pairs together
4 ^    0    ^    0           every pair becomes 0
4                            what's left is the single one
```

**How to read this diagram**

Every number occurs twice, and only one occurs once. Which one? `^` is XOR.

You need three rules: a number XOR itself is 0. A number XOR 0 stays the same. And the order doesn't matter.

1. **First line:** everything is combined with XOR, one after the other.
2. **Second line:** because the order doesn't matter, you may put the pairs together in your mind.
3. **Third line:** each pair becomes 0.
4. **Fourth line:** the 4 is left.

The program doesn't have to look for the pairs. It simply goes through the list once and combines everything. The pairs cancel each other out by themselves, wherever they are.

So O(n) time and only one variable. With a set, you'd also be fast, but you'd need memory for half the numbers.

## 5. Counting and turning round

```python
def ones(n):
    count = 0
    while n: n &= n - 1; count += 1                        # as many rounds as there are ones
    return count

def ones_up_to(n):
    table = [0] * (n + 1)
    for i in range(1, n + 1): table[i] = table[i >> 1] + (i & 1)        # without the last bit, plus the last bit
    return table

def reverse_bits(n, width=32):
    result = 0
    for _ in range(width): result = result << 1 | n & 1; n >>= 1
    return result

def add(a, b, mask=0xFFFFFFFF):
    """Add without +, with 32 bits as on a computer."""
    while b & mask: a, b = a ^ b, (a & b) << 1             # sum without carry, and the carry
    a &= mask
    return a if a <= mask >> 1 else ~(a ^ mask)            # interpret as a negative number

print(ones(13), (13).bit_count(), ones_up_to(8), reverse_bits(0b1011, 8) == 0b11010000, add(5, 9), add(-3, 1))
```

```text
3 3 [0, 1, 1, 2, 1, 2, 2, 3, 1] True 14 -2
```

`ones_up_to` is a small DP: the answer for `i` follows from that for `i // 2`.

Python's whole numbers have no upper limit. That's why, with tasks for 32 bits, you need the mask. In other languages, the numbers simply overflow there.

## 6. Bit masks as sets

A number as a set: bit k is 1 if element k is in it. Tiny, and quick to compare:

```python
READ, WRITE, SHARE, ADMIN = (1 << k for k in range(4))
def names(mask): return [n for n, bit in (("read", READ), ("write", WRITE), ("share", SHARE), ("admin", ADMIN)) if mask & bit]

editor = READ | WRITE
print(names(editor), "| may share?", bool(editor & SHARE), "| with share:", names(editor | SHARE), "| without write:", names(editor & ~WRITE))
items = ["a", "b", "c"]
print([[items[k] for k in range(3) if mask >> k & 1] for mask in range(1 << 3)])               # all the subsets
```

```text
['read', 'write'] | may share? False | with share: ['read', 'write', 'share'] | without write: ['read']
[[], ['a'], ['b'], ['a', 'b'], ['c'], ['a', 'c'], ['b', 'c'], ['a', 'b', 'c']]
```

In your own code, `enum.Flag` is more readable. You meet masks in Unix permissions (`chmod 640`), networks (`/24`), and old database columns.

```mermaid
flowchart LR
    A["10.0.1.37<br/>IP address"] --> C["AND"]
    B["255.255.255.0<br/>mask of /24"] --> C
    C --> D["10.0.1.0<br/>network"]
```

**How to read this diagram**

You have the IP address of a computer and want to know which network it's in. AND keeps a bit only if there's a 1 in **both** numbers.

1. **At the top, the address** 10.0.1.37.
2. **Below it, the mask** 255.255.255.0. 255 consists of eight ones, and 0 of eight zeros.
3. **AND:** where the mask has ones, the address stays as it is: 10.0.1. Where it has zeros, everything becomes 0.
4. **The result** is the network, 10.0.1.0.

So a mask works like a stencil: it lets some bits through and covers the others.

`/24` means that the first 24 bits are ones. Now you can also read the CIDR notation of a VPC: two computers are in the same subnet if the same number comes out for both after the AND.

## 7. Counting with a dictionary: squares

*Points come one after the other. How many squares does a new one form?* Not a trick with formulas, but: the diagonally opposite point determines the other two.

```python
from collections import Counter

class Squares:
    def __init__(self): self.points = Counter()
    def add(self, p): self.points[p] += 1
    def count(self, p):
        x, y = p
        return sum(n * self.points[x, b] * self.points[a, y] for (a, b), n in list(self.points.items()) if abs(a - x) == abs(b - y) != 0)

s = Squares()
for p in ((3, 10), (11, 2), (3, 2)): s.add(p)
print(s.count((11, 10)), s.count((14, 8)))
```

```text
1 0
```

## 8. Practice problems

Eight with mathematics and seven with bits, the last of the NeetCode 150:

| Problem | Level | Hint |
|---|---|---|
| [Rotate Image](https://leetcode.com/problems/rotate-image/) | Medium | Diagonal, then turn rows round |
| [Spiral Matrix](https://leetcode.com/problems/spiral-matrix/) | Medium | Four edges that move together |
| [Set Matrix Zeroes](https://leetcode.com/problems/set-matrix-zeroes/) | Medium | First find, then write |
| [Happy Number](https://leetcode.com/problems/happy-number/) | Easy | Does it repeat itself? |
| [Plus One](https://leetcode.com/problems/plus-one/) | Easy | 9 becomes 0 |
| [Pow(x, n)](https://leetcode.com/problems/powx-n/) | Medium | Halve |
| [Multiply Strings](https://leetcode.com/problems/multiply-strings/) | Medium | Places i + j and i + j + 1 |
| [Detect Squares](https://leetcode.com/problems/detect-squares/) | Medium | Diagonal point |
| [Single Number](https://leetcode.com/problems/single-number/) | Easy | XOR |
| [Number of 1 Bits](https://leetcode.com/problems/number-of-1-bits/) | Easy | Delete the lowest 1 |
| [Counting Bits](https://leetcode.com/problems/counting-bits/) | Easy | From i // 2 |
| [Reverse Bits](https://leetcode.com/problems/reverse-bits/) | Easy | Push one out, one in |
| [Missing Number](https://leetcode.com/problems/missing-number/) | Easy | XOR or sum |
| [Sum of Two Integers](https://leetcode.com/problems/sum-of-two-integers/) | Medium | XOR and carry |
| [Reverse Integer](https://leetcode.com/problems/reverse-integer/) | Medium | Check the limit before multiplying |

## How an AI Engineer uses this

**1-bit embeddings.** Instead of 1,024 numbers of 4 bytes each, you only store the sign: 1,024 bits = 128 bytes, a 32nd. Two vectors are compared by XOR, and one counts the ones (**Hamming distance**): how many signs are different?

```python
import numpy as np

rng = np.random.default_rng(0)
topics = rng.normal(size=(200, 1024))
docs = topics[rng.integers(200, size=20_000)] + 1.2 * rng.normal(size=(20_000, 1024))
docs /= np.linalg.norm(docs, axis=1, keepdims=True)
bits = np.packbits(docs > 0, axis=1)
print(f"{docs.astype(np.float32).nbytes / 1e6:.0f} MB becomes {bits.nbytes / 1e6:.1f} MB")

def search(q, k=10, candidates=100):
    distance = np.bitwise_count(bits ^ np.packbits(q > 0)).sum(axis=1)                       # XOR and count
    rough = np.argpartition(distance, candidates)[:candidates]
    return set(rough[np.argsort(-(docs[rough] @ q))[:k]].tolist()), set(np.argsort(distance)[:k].tolist())

rescored = only_bits = 0
for i in range(50):
    q = docs[i] + 0.02 * rng.normal(size=1024); exact = set(np.argsort(-(docs @ q))[:10].tolist())
    a, b = search(q); rescored += len(a & exact); only_bits += len(b & exact)
print(f"recall@10 with bits only {only_bits / 500:.0%}, with the best 100 calculated exactly {rescored / 500:.0%}")
```

```text
82 MB becomes 2.6 MB
recall@10 with bits only 41%, with the best 100 calculated exactly 100%
```

Roughly with bits, then the best 100 exactly: that's how vector databases save up to 97% of the memory. The "exact" part may lie on the disk, because only 100 of them are read.

## Common mistakes

- Precedence: `a & 1 == 0` is `a & (1 == 0)` in C, but in Python `(a & 1) == 0`. Use brackets and nobody has to think about it.
- `^` isn't a power. In Python, that's `**`.
- Changing a matrix while still looking for zeros in it.
- `[[0] * n] * n` as a matrix.
- Forgetting 32-bit limits if the task mentions them.
- Tricks where readable code would do.

## Interview questions with answers

**Question 1: In a list, every number occurs twice, except one. Find it with O(1) memory.**

**Answer:** With a set or counter, it would be O(n) memory. With XOR, it goes without: a number with itself gives 0, with 0 itself, and the order doesn't matter. So I combine all of them, the pairs cancel each other out, and the single one is left. O(n) time, O(1) memory. If the others occur three times, one counts for each bit position how often it's 1, modulo 3.

**Why it matters:** A classic. First mention the simple solution with the set.

**Real example:** The same property is in RAID and checksums: if one part is missing, one gets it back through XOR of the others.

**Follow-up:** Two single numbers? **Answer:** XOR of all gives `a ^ b`. Any 1 in it is a position in which both differ. By it, divide the numbers into two groups, and in each one, one is left.

---

**Question 2: How do you check whether a number is a power of two?**

**Answer:** A power of two has exactly one 1 in binary. `n & (n - 1)` deletes the lowest 1, so 0 is left. The check: `n > 0 and n & (n - 1) == 0`. The condition `n > 0` is necessary, because 0 would otherwise count as one. O(1).

**Why it matters:** Short, and the edge case 0 shows care.

**Real example:** Many memory sizes and batch sizes are powers of two, and libraries check it in exactly this way.

**Follow-up:** Next larger power of two? **Answer:** `1 << (n - 1).bit_length()` for n >= 1.

### More questions, short answers

1. **What does `x ^ x` give?** 0.
2. **How do you count ones in Python?** `n.bit_count()`.
3. **What's the Hamming distance?** The number of positions in which two bit sequences differ.
4. **How do you rotate a matrix?** Mirror along the diagonal, turn each row round.

## Quick revision

- `% 10`, `// 10` for digits. `% n` runs in a circle.
- `zip(*m)` swaps rows and columns.
- XOR: pairs disappear.
- `n & (n - 1)` deletes the lowest 1.
- Bit masks are small, quick sets.

## Quick self-check

1. What's `6 ^ 3` in binary and decimal?
2. How do you test whether bit 5 of `x` is set?
3. Why does the sum formula also solve "missing number"?

<details>
<summary>Answers</summary>

1. `110 ^ 011 = 101`, so 5.
2. `x >> 5 & 1`, or `x & (1 << 5) != 0` with brackets.
3. The sum from 0 to n is known. What's missing in the actual sum is the number.

</details>

## Resources

- [NeetCode: bit manipulation](https://neetcode.io/roadmap): videos for the last fifteen tasks
- [Bit Twiddling Hacks](https://graphics.stanford.edu/~seander/bithacks.html): the famous collection
- [Python wiki: bit manipulation](https://wiki.python.org/moin/BitManipulation): with many examples

---

**Practise:** [the exercises for Topic 6](exercises/tasks.md) cover all the sub-topics of Dynamic programming and greedy.

**Previous:** [15: Greedy and intervals](15_greedy_and_intervals.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_06_dynamic_programming_and_greedy/16_math_and_bits.md)*
