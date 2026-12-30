# 9: Trees, BFS and DFS

**[Topic 4: Trees, tries and heaps](../README.md#topic-4-trees-tries-and-heaps)** · **Sub-topic 9 of 16** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [8: Recursion](../topic_03_linked_lists_and_recursion/08_recursion.md) · **Next:** [10: Tries](10_tries.md)

---

## Overview

A tree is a node with children that are trees themselves. That's why nearly every tree task has a solution of five lines, as soon as you think recursively: "assume I know the answer for the left and right parts. What do I make of it?" In this sub-topic, you learn this way of thinking, the two orders of visiting (depth and breadth), and search trees.

**After this sub-topic you can**

- solve most tree tasks with one template
- choose between DFS and BFS
- distinguish information that goes up from information that goes down
- use the order in a search tree
- store and restore trees

**Why an AI Engineer needs it:** documents with sections, folders, HTML, JSON, database indexes, decision trees, traces with nested steps: all trees. In interviews, it's one of the most frequent groups of all.

## 1. Building and looking

```mermaid
flowchart TD
    A((4)) --> B((2))
    A --> C((7))
    B --> D((1))
    B --> E((3))
    C --> F((6))
    C --> G((9))
```

**How to read this diagram**

At the top is the root, the 4. Each node has at most two children, one on the left and one on the right.

1. **The 4** has the children 2 and 7.
2. **The 2** has the children 1 and 3, and the 7 has 6 and 9.
3. **1, 3, 6 and 9** have no children. They're called leaves.

Each node is itself the beginning of a smaller tree. The 2 with its two children is a complete tree. That's why recursion fits so well here: solve the task for the left and for the right subtree, and then put the two answers together.

This tree is also sorted: everything to the left of a node is smaller, and everything to the right is larger. That's a **search tree**, and it's what section 6 is about.

```python
from collections import deque

class Tree:
    def __init__(self, value, left=None, right=None): self.value, self.left, self.right = value, left, right

def build(values):
    """From a list by level, None = missing (as on LeetCode)."""
    if not values: return None
    it = iter(values); root = Tree(next(it)); queue = deque([root])
    while queue:
        node = queue.popleft()
        for side in ("left", "right"):
            v = next(it, None)
            if v is not None: child = Tree(v); setattr(node, side, child); queue.append(child)
    return root

root = build([4, 2, 7, 1, 3, 6, 9])
print(root.value, root.left.value, root.right.right.value)
```

```text
4 2 9
```

**Depth**: longest way from the root down. A **balanced** tree with n nodes has log n levels, a crooked one up to n. That decides whether operations take 20 steps or a million.

## 2. The template

```text
def solve(node):
    if not node: return <answer for an empty tree>
    left, right = solve(node.left), solve(node.right)
    return <make something of left, right and node.value>
```

```python
def depth(node): return 0 if not node else 1 + max(depth(node.left), depth(node.right))
def size(node): return 0 if not node else 1 + size(node.left) + size(node.right)

def invert(node):
    if node: node.left, node.right = invert(node.right), invert(node.left)
    return node

def same(a, b):
    if not a or not b: return a is b                              # both empty, or only one
    return a.value == b.value and same(a.left, b.left) and same(a.right, b.right)

def contains(tree, part): return same(tree, part) or bool(tree and (contains(tree.left, part) or contains(tree.right, part)))

print(depth(root), size(root), same(root, build([4, 2, 7, 1, 3, 6, 9])), contains(root, build([7, 6, 9])))
```

```text
3 7 True True
```

Everything O(n): each node is visited once. (`contains`: O(n x m).) Memory: the depth of the tree, for the call stack.

**The most important decision** is the first line: what does an empty tree return? Depth 0, sum 0, "balanced" True, minimum infinite.

```mermaid
flowchart BT
    D(("1")) -->|"1"| B(("2"))
    E(("3")) -->|"1"| B
    F(("6")) -->|"1"| C(("7"))
    G(("9")) -->|"1"| C
    B -->|"1 + max(1, 1) = 2"| A(("4"))
    C -->|"2"| A
    A -->|"1 + max(2, 2) = 3"| R["depth 3"]
```

**How to read this diagram**

You're looking for the depth of the tree. The arrows go **upwards**, because the answers come from below.

1. **The leaves 1, 3, 6 and 9** have no children. They report 1.
2. **The 2** gets two answers, 1 and 1. It takes the larger one and adds itself: 2.
3. **The 7** does the same thing: 2.
4. **The 4** gets 2 and 2 and reports 3.

Every node only looks at what its two children report, and passes on one number. No node knows the whole tree.

With this one idea, you can solve most tree tasks. You only change what's reported: with "sum of all values", it's `left + right + value`, and with "number of nodes", it's `left + right + 1`. So always ask first: what do I need from my children, and what do I tell my parent?

## 3. When the answer isn't what goes up

*The diameter: the longest way between any two nodes.* It doesn't have to go through the root! At each node, two things are different:

- **What I report upwards**: my depth. A way can only continue on one side.
- **What might be the answer**: left depth + right depth, with the bend in me.

```python
def diameter(root):
    best = 0
    def down(node):
        nonlocal best
        if not node: return 0
        left, right = down(node.left), down(node.right)
        best = max(best, left + right)                            # bend here
        return 1 + max(left, right)                               # only one side goes up
    down(root)
    return best

def max_path_sum(root):
    best = float("-inf")
    def down(node):
        nonlocal best
        if not node: return 0
        left, right = max(0, down(node.left)), max(0, down(node.right))      # rather leave out negative ones
        best = max(best, node.value + left + right)
        return node.value + max(left, right)
    down(root)
    return best

def is_balanced(root):
    def down(node):                                               # depth, or -1 = not balanced
        if not node: return 0
        left, right = down(node.left), down(node.right)
        return -1 if -1 in (left, right) or abs(left - right) > 1 else 1 + max(left, right)
    return down(root) != -1

print(diameter(build([1, 2, 3, 4, 5])), max_path_sum(build([-10, 9, 20, None, None, 15, 7])), is_balanced(build([1, 2, None, 3])))
```

```text
3 42 False
```

Three tasks (easy, hard, easy) with the same structure. Whoever has seen that "what I return" and "what I collect" are allowed to be different has understood half of all the tree tasks.

## 4. Giving something downwards

*How many nodes are at least as large as everything above them on the way?* Here, a node needs information from above. So it comes along as an argument:

```python
def good_nodes(node, highest=float("-inf")):
    if not node: return 0
    highest = max(highest, node.value)
    return (node.value >= highest) + good_nodes(node.left, highest) + good_nodes(node.right, highest)

def paths(node, so_far=()):
    if not node: return []
    so_far = (*so_far, node.value)
    return ["/".join(map(str, so_far))] if not node.left and not node.right else paths(node.left, so_far) + paths(node.right, so_far)

print(good_nodes(build([3, 1, 4, 3, None, 1, 5])), paths(root))
```

```text
4 ['4/2/1', '4/2/3', '4/7/6', '4/7/9']
```

## 5. BFS: level by level

DFS goes into the depth, with recursion or a stack. **BFS** goes in breadth, with a queue. As soon as "level", "row" or "nearest" is in the task: BFS.

```python
def levels(root):
    result, queue = [], deque([root] if root else [])
    while queue:
        row = []
        for _ in range(len(queue)):                               # exactly this one level
            node = queue.popleft(); row.append(node.value)
            queue.extend(c for c in (node.left, node.right) if c)
        result.append(row)
    return result

print(levels(root), "| seen from the right:", [row[-1] for row in levels(root)])
```

```text
[[4], [2, 7], [1, 3, 6, 9]] | seen from the right: [4, 7, 9]
```

`for _ in range(len(queue))` is the trick: the length is recorded **before** the children of the next level are added.

```text
queue at the beginning of each round        row
[4]                                         4
[2, 7]                                      2 7
[1, 3, 6, 9]                                1 3 6 9
[]                                          finished
```

**How to read this diagram**

You want to visit the tree row by row. In the middle, there's a queue. Each line is one round.

1. **Round 1:** only the 4 is in the queue. It's taken out, and its children 2 and 7 are put in.
2. **Round 2:** 2 and 7 are in it. Both are taken out, and their four children are put in.
3. **Round 3:** 1, 3, 6 and 9. They have no children.
4. **The queue is empty:** finished.

At the beginning of each round, exactly one complete row is in the queue. So remember its length at the beginning, `for _ in range(len(queue))`, and take out exactly this many. Without this, the children of the next row would be mixed in.

You need this for questions such as "the largest value in each row" or "what do you see from the right?".

## 6. Search trees

In a **binary search tree** (BST), everything on the left is smaller and everything on the right is larger. It follows that:

- **Searching** goes in O(depth): each time, one side is out.
- **Inorder** (left, myself, right) delivers everything **sorted**.

```python
def inorder(node): return [] if not node else inorder(node.left) + [node.value] + inorder(node.right)

def is_search_tree(node, low=float("-inf"), high=float("inf")):
    if not node: return True
    return low < node.value < high and is_search_tree(node.left, low, node.value) and is_search_tree(node.right, node.value, high)

def kth_smallest(root, k):
    stack, node = [], root
    while True:
        while node: stack.append(node); node = node.left          # as far to the left as possible
        node = stack.pop(); k -= 1
        if k == 0: return node.value
        node = node.right

def common_ancestor(node, a, b):
    while True:
        if a < node.value and b < node.value: node = node.left
        elif a > node.value and b > node.value: node = node.right
        else: return node.value                                   # here, their ways part

print(inorder(root), is_search_tree(root), is_search_tree(build([5, 1, 7, None, None, 3, 9])), kth_smallest(root, 3), common_ancestor(root, 1, 3))
```

```text
[1, 2, 3, 4, 6, 7, 9] True False 3 2
```

The usual mistake with `is_search_tree`: only comparing with the direct children. In the second example, 3 is smaller than its parent 7 (right!), but lies in the right part of 5 (wrong!). That's why the permitted range goes along.

If one inserts sorted data, the tree becomes a crooked list with O(n). Databases use **B-trees**, which stay balanced, and whose nodes have hundreds of children, so that three levels are enough for many millions of rows ([Indexes and query plans](../../04_sql_and_data/topic_02_postgres_for_applications/04_indexes_and_query_plans.md)).

```text
searching for 6

        4            6 > 4: to the right, the whole left side is out
      /   \
     2     7         6 < 7: to the left
    / \   / \
   1   3 6   9       found after 3 steps instead of 7
```

**How to read this diagram**

In a search tree, everything to the left of a node is smaller, and everything to the right is larger. You're looking for the 6.

1. **At the 4:** 6 is larger, so go to the right. The whole left side with 1, 2 and 3 can't contain it.
2. **At the 7:** 6 is smaller, so go to the left.
3. **There's the 6.** Found.

3 steps instead of 7. With a million nodes, about 20 are enough, just like with binary search. It's the same idea, only drawn as a tree.

This only holds if the tree is **balanced**. If you insert 1, 2, 3, 4, 5 one after the other, each one hangs to the right of the previous one. The tree is then a long line, and you're back at O(n). The indexes of databases therefore rebalance themselves all the time.

## 7. Storing and restoring

```python
def save(node): return "#" if not node else f"{node.value},{save(node.left)},{save(node.right)}"

def load(text):
    parts = iter(text.split(","))
    def read():
        v = next(parts)
        if v == "#": return None
        return Tree(int(v), read(), read())                       # first left, then right
    return read()

def from_orders(preorder, inorder):
    """Preorder says who's the root, inorder says what's to the left and right of it."""
    place, it = {v: i for i, v in enumerate(inorder)}, iter(preorder)
    def make(low, high):
        if low > high: return None
        v = next(it); return Tree(v, make(low, place[v] - 1), make(place[v] + 1, high))
    return make(0, len(inorder) - 1)

print(save(build([1, 2, 3])), same(load(save(root)), root), levels(from_orders([3, 9, 20, 15, 7], [9, 3, 15, 20, 7])))
```

```text
1,2,#,#,3,#,# True [[3], [9, 20], [15, 7]]
```

The `#` for empty places makes the order unambiguous. Without it, one wouldn't know where a part ends.

## 8. Practice problems

Fifteen of the NeetCode 150:

| Problem | Level | Hint |
|---|---|---|
| [Invert Binary Tree](https://leetcode.com/problems/invert-binary-tree/) | Easy | Template |
| [Maximum Depth of Binary Tree](https://leetcode.com/problems/maximum-depth-of-binary-tree/) | Easy | Template |
| [Diameter of Binary Tree](https://leetcode.com/problems/diameter-of-binary-tree/) | Easy | Collect and return are different |
| [Balanced Binary Tree](https://leetcode.com/problems/balanced-binary-tree/) | Easy | Depth, or a signal |
| [Same Tree](https://leetcode.com/problems/same-tree/) | Easy | Two trees at the same time |
| [Subtree of Another Tree](https://leetcode.com/problems/subtree-of-another-tree/) | Easy | "Same" at every node |
| [Lowest Common Ancestor of a BST](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/) | Medium | Where do the ways part? |
| [Level Order Traversal](https://leetcode.com/problems/binary-tree-level-order-traversal/) | Medium | BFS with a recorded length |
| [Right Side View](https://leetcode.com/problems/binary-tree-right-side-view/) | Medium | Last one of each level |
| [Count Good Nodes](https://leetcode.com/problems/count-good-nodes-in-binary-tree/) | Medium | Give the maximum downwards |
| [Validate Binary Search Tree](https://leetcode.com/problems/validate-binary-search-tree/) | Medium | Give the range downwards |
| [Kth Smallest Element in a BST](https://leetcode.com/problems/kth-smallest-element-in-a-bst/) | Medium | Inorder is sorted |
| [Construct from Preorder and Inorder](https://leetcode.com/problems/construct-binary-tree-from-preorder-and-inorder-traversal/) | Medium | The first of preorder is the root |
| [Binary Tree Maximum Path Sum](https://leetcode.com/problems/binary-tree-maximum-path-sum/) | Hard | Like diameter, leave out negative ones |
| [Serialize and Deserialize](https://leetcode.com/problems/serialize-and-deserialize-binary-tree/) | Hard | Write down empty places too |

## How an AI Engineer uses this

A handbook has chapters, sections and subsections. For better chunks, you'd like the **path of the headings** in front of each piece: "Travel > Flights > Baggage". So the document becomes a tree, and the path is given downwards:

```python
def outline(markdown):
    root = {"title": "", "level": 0, "text": [], "children": []}; stack = [root]
    for line in markdown.splitlines():
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            while stack[-1]["level"] >= level: stack.pop()            # back up to the parent
            node = {"title": line.lstrip("# "), "level": level, "text": [], "children": []}
            stack[-1]["children"].append(node); stack.append(node)
        elif line.strip(): stack[-1]["text"].append(line)
    return root

def chunks(node, path=()):
    path = (*path, node["title"]) if node["title"] else path
    own = [f"{' > '.join(path)}: {' '.join(node['text'])}"] if node["text"] else []
    return own + [c for child in node["children"] for c in chunks(child, path)]

for c in chunks(outline("# Travel\nApply first.\n## Flights\nBook economy.\n### Baggage\nOne piece.\n## Trains\nSecond class.")): print(c)
```

```text
Travel: Apply first.
Travel > Flights: Book economy.
Travel > Flights > Baggage: One piece.
Travel > Trains: Second class.
```

"One piece." means nothing by itself. With the path, the search finds it for "how much luggage on a flight?". Building with a stack, reading with recursion: two patterns from this subject in 15 lines, and in a real project worth several points of recall.

## Common mistakes

- Forgetting `if not node`, or testing for it too late.
- With a search tree, only looking at direct children.
- Calculating the depth anew at each node: O(n^2). Take depth and answer in one pass.
- `len(queue)` within the loop instead of beforehand.
- `if node.value:` instead of `if node:`. The value 0 is false!
- With DFS on crooked trees, exceeding the recursion limit.

## Interview questions with answers

**Question 1: DFS or BFS: when do you use which?**

**Answer:** DFS, mostly recursively, if the answer of a node follows from its subtrees or its way from the root: depth, sums, validity. BFS with a queue if it's about levels or the **shortest** way, because the nearest nodes are visited first. Memory: DFS needs the depth, BFS the width, in a complete tree the last level alone is half of all the nodes. Both are O(n) time.

**Why it matters:** The basis for all tasks with trees and graphs.

**Real example:** Collecting texts from a document tree: DFS. Finding the nearest common superior: BFS or the way upwards.

**Follow-up:** Can one do levels with DFS? **Answer:** Yes, by giving the level downwards and appending to `result[level]`.

---

**Question 2: Check whether a tree is a valid search tree.**

**Answer:** Each node has a permitted range. The root may be anything. When going to the left, the parent's value becomes the upper limit, to the right the lower limit. If a node lies outside, it's invalid. O(n) time, O(depth) memory. The frequent mistake is only comparing with direct children: a value deep in the right part can be smaller than the root. Alternative: inorder has to be strictly rising.

**Why it matters:** A favourite task, because nearly everybody makes the mistake at first.

**Real example:** The same principle of "giving limits downwards" helps with nested rights: a folder may only narrow, never widen.

**Follow-up:** What if equal values are permitted? **Answer:** Clarify on which side, and then use `<=` on that side.

### More questions, short answers

1. **What does inorder deliver for a search tree?** The values sorted.
2. **What's the time for searching in a balanced tree?** O(log n).
3. **Preorder, inorder, postorder?** Myself first, in the middle, last.
4. **Why do databases use B-trees?** Few levels, so few reads from the disk, and always balanced.

## Quick revision

- Empty tree first, then trust left and right.
- Return upwards, collect outside, give downwards.
- Levels: queue and recorded length.
- Search tree: range downwards, inorder sorted.
- O(n) time, O(depth) memory.

## Quick self-check

1. What does "sum of all values" look like with the template?
2. Why does `max_path_sum` return only one side?
3. A search tree from 1, 2, 3, 4, 5, inserted in this order: how deep is it?

<details>
<summary>Answers</summary>

1. `0 if not node else node.value + total(node.left) + total(node.right)`.
2. A way that continues upwards can't go down on both sides.
3. 5: each value hangs to the right of the previous one.

</details>

## Resources

- [NeetCode: trees](https://neetcode.io/roadmap): videos for the fifteen tasks
- [VisuAlgo: binary search tree](https://visualgo.net/en/bst): inserting and deleting, animated
- [Use the index, Luke: anatomy of an index](https://use-the-index-luke.com/sql/anatomy): trees in databases

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Trees, tries and heaps.

**Previous:** [8: Recursion](../topic_03_linked_lists_and_recursion/08_recursion.md) · **Next:** [10: Tries](10_tries.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_04_trees_and_heaps/09_trees.md)*
