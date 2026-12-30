# 10: Tries

**[Topic 4: Trees, tries and heaps](../README.md#topic-4-trees-tries-and-heaps)** · **Sub-topic 10 of 16** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [9: Trees, BFS and DFS](09_trees.md) · **Next:** [11: Heaps](11_heaps.md)

---

## Overview

A trie (pronounced "try") is a tree of letters. Words with the same beginning share the way. This way, it answers a question that a dictionary can't: **"what begins with ...?"** In this sub-topic, you build one, use it for suggestions and for searching with wildcards, and combine it with backtracking.

**After this sub-topic you can**

- build a trie with insert, search and prefix
- suggest completions
- search with a wildcard
- find many words at the same time in a grid
- say when a sorted list is enough

**Why an AI Engineer needs it:** autocompletion, recognising thousands of product names in a text, tokenizers, and the prefix cache of LLM servers: a tree of token sequences in which requests with the same beginning share their calculations.

## 1. The structure

```mermaid
flowchart LR
    R(( )) -->|c| C(( )) -->|a| A(( ))
    A -->|r| CAR(("car")) -->|t| CART(("cart"))
    A -->|t| CAT(("cat"))
    R -->|d| D(( )) -->|o| O(( )) -->|g| DOG(("dog"))
```

**How to read this diagram**

Read the words by following the letters on the arrows from left to right. The empty circle on the left is the beginning.

1. **c, a, r** leads to `car`. With one more `t`, you get to `cart`.
2. **c, a, t** leads to `cat`. The way through `c` and `a` is the same. It's only stored once.
3. **d, o, g** is a way of its own.

If somebody types `ca`, you go two steps, and everything that comes after it is a suggestion: car, cart, cat. You don't have to look at `dog` at all. That's how the completion in a search box works.

The time doesn't depend on how many words are stored, but only on how long the word is.

Each edge is a letter. `car`, `cart` and `cat` share `ca`. A node needs two things: its children, and whether a word **ends** here. `ca` is a way, but not a word.

```python
class Trie:
    def __init__(self): self.children, self.is_word = {}, False

    def insert(self, word):
        node = self
        for c in word: node = node.children.setdefault(c, Trie())
        node.is_word = True

    def find(self, prefix):
        node = self
        for c in prefix:
            node = node.children.get(c)
            if node is None: return None
        return node

    def search(self, word): node = self.find(word); return bool(node and node.is_word)
    def starts_with(self, prefix): return self.find(prefix) is not None

t = Trie()
for w in ("car", "cart", "cat", "dog"): t.insert(w)
print(t.search("car"), t.search("ca"), t.starts_with("ca"), t.search("cars"), t.starts_with("x"))
```

```text
True False True False False
```

The effort only depends on the **length of the word**, not on how many words are inside: O(L). With a million words, a search for `cart` is four steps.

## 2. Suggestions

Go to the node of the prefix, then collect everything below it:

```python
def suggest(trie, prefix, limit=3):
    node, result = trie.find(prefix), []
    def collect(node, word):
        if len(result) == limit: return
        if node.is_word: result.append(word)
        for c in sorted(node.children): collect(node.children[c], word + c)
    if node: collect(node, prefix)
    return result

print(suggest(t, "ca"), suggest(t, "d"), suggest(t, "z"))
```

```text
['car', 'cart', 'cat'] ['dog'] []
```

For real autocompletion, one would like the **most frequent** ones, not the first by alphabet. For this, one stores the best three in each node when inserting. Then the answer is there immediately: "store the answer along with it", like with the MinStack ([5](../topic_02_pointers_windows_stacks/05_stacks.md#4-a-stack-that-knows-its-minimum)).

## 3. With a wildcard

*`.` stands for any letter.* At a dot, one has to try out all the children: recursion.

```python
def matches(node, pattern, i=0):
    if i == len(pattern): return node.is_word
    if pattern[i] == ".": return any(matches(child, pattern, i + 1) for child in node.children.values())
    child = node.children.get(pattern[i])
    return child is not None and matches(child, pattern, i + 1)

print(matches(t, "c.t"), matches(t, "..g"), matches(t, "c.."), matches(t, "...."), matches(t, "."))
```

```text
True True True True False
```

In the worst case (only dots), the whole trie is visited.

## 4. Many words in a grid

*Which of these words can be laid in a grid of letters, from neighbour to neighbour, without using a field twice?*

One search per word (**Word Search**) becomes slow with 10,000 words. With a trie, one searches for **all at the same time**: start at each field, and only go on as long as the way exists in the trie.

```python
def find_words(grid, words):
    root = Trie()
    for w in words: root.insert(w)
    rows, cols, found = len(grid), len(grid[0]), set()

    def go(r, c, node, word):
        if not (0 <= r < rows and 0 <= c < cols) or grid[r][c] not in node.children: return
        letter, node = grid[r][c], node.children[grid[r][c]]
        word += letter
        if node.is_word: found.add(word)
        grid[r][c] = "#"                                              # used
        for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)): go(r + dr, c + dc, node, word)
        grid[r][c] = letter                                           # give it back

    for r in range(rows):
        for c in range(cols): go(r, c, root, "")
    return sorted(found)

grid = [list(row) for row in ("oaan", "etae", "ihkr", "iflv")]
print(find_words(grid, ["oath", "pea", "eat", "rain"]))
```

```text
['eat', 'oath']
```

Marking and giving back is backtracking ([12: Backtracking](../topic_05_backtracking_and_graphs/12_backtracking.md)).

## 5. When not a trie?

In Python, a trie with a dictionary per node needs a lot of memory: around 200 to 400 bytes per node. Often there's something simpler:

```python
import bisect

words = sorted(["car", "cart", "cat", "dog", "dot"])
def with_prefix(prefix):
    i = bisect.bisect_left(words, prefix)
    j = bisect.bisect_left(words, prefix + "\uffff")                  # behind everything that begins with it
    return words[i:j]
print(with_prefix("ca"), with_prefix("do"), with_prefix("x"))
```

```text
['car', 'cart', 'cat'] ['dog', 'dot'] []
```

A sorted list with binary search answers prefixes in O(log n), without additional memory. That's also how an index in the database works for `LIKE 'ca%'`. So a trie is worthwhile if words are constantly added, if one goes letter by letter (as while typing), with wildcards, and if many patterns are searched for at the same time.

## 6. Practice problems

Three of the NeetCode 150:

| Problem | Level | Hint |
|---|---|---|
| [Implement Trie](https://leetcode.com/problems/implement-trie-prefix-tree/) | Medium | Children and "a word ends here" |
| [Design Add and Search Words](https://leetcode.com/problems/design-add-and-search-words-data-structure/) | Medium | Recursion at the dot |
| [Word Search II](https://leetcode.com/problems/word-search-ii/) | Hard | Trie and backtracking together |

## How an AI Engineer uses this

**Recognising products.** Your company has 30,000 product names. In every support message, all the names should be recognised, so that the search can filter by them. 30,000 times `name in text` per message is 40 ms and finds "Pro" within "Profile". A trie of **words** instead of letters goes over the text once and takes the longest hit:

```python
def build_word_trie(names):
    root = {}
    for name in names:
        node = root
        for w in name.lower().split(): node = node.setdefault(w, {})
        node["*"] = name                                              # end, with the original name
    return root

def find_names(text, root):
    words, i, hits = text.lower().replace("?", " ").replace(",", " ").split(), 0, []
    while i < len(words):
        node, best = root, None
        for j in range(i, len(words)):
            node = node.get(words[j])
            if node is None: break
            if "*" in node: best = (node["*"], j)                     # remember the longest so far
        if best: hits.append(best[0]); i = best[1] + 1
        else: i += 1
    return hits

names = build_word_trie(["Cloud Backup", "Cloud Backup Pro", "Mail Guard"])
print(find_names("Does Cloud Backup Pro work with Mail Guard, or only Cloud Backup?", names))
```

```text
['Cloud Backup Pro', 'Mail Guard', 'Cloud Backup']
```

**The prefix cache** of vLLM and SGLang is the same idea at a large scale. SGLang calls it **RadixAttention**: a tree in which every edge is a sequence of tokens. A new request goes along the tree as far as it matches, and only the rest has to be calculated ([Serving models with vLLM](../../14_fine_tuning_and_llmops/topic_02_llmops/06_serving_with_vllm.md#2-the-memory-decides)). Now it's also clear why a timestamp at the beginning destroys everything: the way parts at the very first edge.

## Common mistakes

- Forgetting `is_word`: then `ca` is a word.
- Handing over the list of children as a default argument, so that all the nodes share it.
- Collecting all the completions, although only three are wanted.
- With the grid, not giving the field back.
- A trie where a set or a sorted list would be enough.

## Interview questions with answers

**Question 1: When do you use a trie instead of a hash set?**

**Answer:** For exact lookup, a set is quicker, simpler and smaller. A trie can do things that a set can't: find everything with a prefix, complete while typing, search with wildcards, and check many patterns in one pass. The search takes O(length), regardless of how many words there are. The disadvantage is memory, especially in Python. If the words rarely change, a sorted list with binary search is a good alternative for prefixes.

**Why it matters:** They'd like to hear that you don't use the fancier structure for its own sake.

**Real example:** Recognising 30,000 product names in one pass over the text, with the longest hit.

**Follow-up:** How would you save memory? **Answer:** Combine chains without branches into one edge (radix tree), or arrays instead of dictionaries.

---

**Question 2: Design the autocompletion for a search field.**

**Answer:** Requirements: suggestions in under 100 ms while typing, the most frequent first. In the simple version, a trie in memory in which each node already stores its ten most frequent completions, built every night from the search log. So a request is only: go to the node, return the list. In front of it, a cache, since short prefixes come again and again, and in the browser a pause of 150 ms before asking. For very large amounts, distribute by the first letters. In addition: filter offensive ones, tolerate typing mistakes, personal suggestions with rights.

**Why it matters:** A classic system design task with a trie at its core.

**Real example:** In our search, precalculated lists for the 5,000 most frequent prefixes covered 92% of the requests.

**Follow-up:** How do new terms get in quickly? **Answer:** A small second trie for the last hours, whose results are merged with the large one.

### More questions, short answers

1. **Costs of inserting?** O(length of the word).
2. **What's a radix tree?** A trie in which chains without branches are one edge.
3. **How does a trie sort words?** Visit the children in alphabetical order.
4. **Where's a trie in an LLM server?** In the prefix cache.

## Quick revision

- Edge = letter, node = children + "a word ends here".
- O(length), regardless of the number.
- Prefix, wildcard, many patterns: trie. Exact: set.
- Sorted list and `bisect` are often enough.

## Quick self-check

1. How many nodes (without the root) does the trie for `car`, `cart`, `cat` have?
2. What's the difference between `search` and `starts_with`?
3. Why's the trie in "Word Search II" quicker than one search per word?

<details>
<summary>Answers</summary>

1. Five: c, a, r, t (below r), t (below a).
2. `search` additionally demands that a word ends there.
3. Common beginnings are only searched for once, and a way that isn't in any word is broken off immediately.

</details>

## Resources

- [NeetCode: tries](https://neetcode.io/roadmap): videos for the three tasks
- [SGLang and RadixAttention](https://lmsys.org/blog/2024-01-17-sglang/): a prefix tree for LLM requests
- [VisuAlgo](https://visualgo.net/en): data structures, animated

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Trees, tries and heaps.

**Previous:** [9: Trees, BFS and DFS](09_trees.md) · **Next:** [11: Heaps](11_heaps.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_04_trees_and_heaps/10_tries.md)*
