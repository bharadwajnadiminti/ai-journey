# 7: Linked lists

**[Topic 3: Linked lists and recursion](../README.md#topic-3-linked-lists-and-recursion)** · **Sub-topic 7 of 16** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [6: Binary search](../topic_02_pointers_windows_stacks/06_binary_search.md) · **Next:** [8: Recursion](08_recursion.md)

---

## Overview

A linked list consists of nodes, and each one only knows its next one. In Python, you'll hardly ever need one at work. In interviews, they come up often, because they show whether you can work carefully with references. And one real gem is among them: the **LRU cache**, which appears in every second interview.

**After this sub-topic you can**

- change nodes without losing part of the list
- reverse a list, and explain each step
- use a dummy node and slow and fast pointers
- find cycles
- build an LRU cache with O(1)

**Why an AI Engineer needs it:** caches for embeddings, the queue `deque`, the KV cache blocks of an LLM server: inside, they're linked lists. And the practice in thinking with references helps with every bug where "suddenly both lists change" ([Lists and copies](../../01_python_basics/topic_01_fundamentals/03_lists_and_copies.md)).

## 1. What a linked list is

```mermaid
flowchart LR
    H["head"] --> A["1"] --> B["2"] --> C["3"] --> N["None"]
```

**How to read this diagram**

Each box is a node with a value, and each arrow points to the next one. Read it from left to right.

1. **`head`** isn't a node. It's only a name that points to the first one.
2. **1, 2 and 3** each know their successor, and nothing else.
3. **`None`** says: the end is here.

If you want the third one, you have to begin at the front and go from one to the next. There's no `list[2]`. That's the disadvantage compared with a normal list.

The advantage: inserting or removing something only changes one or two arrows. Nobody has to move.

**The most common mistake:** you change an arrow before you've remembered where it pointed to. Then the rest of the list is lost. So store `next_node = node.next` first.

```python
class Node:
    def __init__(self, value, next=None): self.value, self.next = value, next

def build(values):
    head = None
    for v in reversed(values): head = Node(v, head)
    return head

def to_list(node):
    result = []
    while node: result.append(node.value); node = node.next
    return result

head = build([1, 2, 3])
print(to_list(head), to_list(build([])))
```

```text
[1, 2, 3] []
```

| | list in Python | Linked list |
|---|---|---|
| Access to position i | O(1) | O(n) |
| Insert at the beginning | O(n) | O(1) |
| Remove a node that you already have | O(n) | O(1) |
| Memory | Compact, quick | Scattered, slower |

## 2. Reversing

The basic exercise. In every step, one arrow is turned round. But as soon as you turn it round, you lose the rest! So remember it first:

```python
def reverse(head):
    previous = None
    while head:
        rest = head.next              # 1. remember the rest
        head.next = previous          # 2. turn the arrow round
        previous = head               # 3. move both on
        head = rest
    return previous                   # the last one is the new head

print(to_list(reverse(build([1, 2, 3]))), to_list(reverse(build([]))))
```

```text
[3, 2, 1] []
```

```text
None    1 -> 2 -> 3        previous = None, head = 1
None <- 1    2 -> 3        previous = 1,    head = 2
None <- 1 <- 2    3        previous = 2,    head = 3
None <- 1 <- 2 <- 3        previous = 3,    head = None
```

**Draw it.** With linked lists, nobody can do it in their head, not even after ten years.

## 3. The dummy node

*Merge two sorted lists.* The annoying part is the beginning: which node is the new head? A **dummy node** in front of it makes the special case disappear:

```python
def merge(a, b):
    dummy = tail = Node(0)
    while a and b:
        if a.value <= b.value: tail.next, a = a, a.next
        else: tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b                                     # append the rest in one go
    return dummy.next

def remove_nth_from_end(head, n):
    dummy = Node(0, head)
    fast = slow = dummy
    for _ in range(n): fast = fast.next                    # n steps ahead
    while fast.next: fast, slow = fast.next, slow.next     # fast at the end: slow stands just before it
    slow.next = slow.next.next
    return dummy.next

print(to_list(merge(build([1, 4, 6]), build([2, 3, 7, 8]))))
print(to_list(remove_nth_from_end(build([1, 2, 3, 4, 5]), 2)), to_list(remove_nth_from_end(build([1]), 1)))
```

```text
[1, 2, 3, 4, 6, 7, 8]
[1, 2, 3, 5] []
```

The rule: **as soon as the head could change, take a dummy node.** The second example shows why: when removing the only node, there'd otherwise be a special case.

```text
a: 1 -> 4 -> 6           b: 2 -> 3

dummy                                         tail stands at dummy
dummy -> 1                                    1 is smaller, from a
dummy -> 1 -> 2 -> 3                          twice from b, b is empty
dummy -> 1 -> 2 -> 3 -> 4 -> 6                append the rest of a in one go
         ^
         the result begins here: dummy.next
```

**How to read this diagram**

Two sorted lists should become one. `dummy` is an additional node at the very front that contains nothing important.

1. **At the beginning,** there's only `dummy`, and `tail` points to it.
2. **Compare the two front ones:** 1 or 2? 1 is smaller, so it's attached.
3. **Then 4 or 2?** 2. Then 4 or 3? 3. Now `b` is empty.
4. **The rest of `a`,** 4 and 6, is attached in one go. It's already sorted.
5. **The result begins at `dummy.next`.**

What's the dummy for? Without it, the first element would be a special case: "if the result is still empty, then set head, otherwise attach". With the dummy, there's always something you can attach to, and the special case disappears.

Use it whenever the head of a list could change.

## 4. Slow and fast

One pointer takes one step, the other two.

**Middle:** if the fast one is at the end, the slow one is in the middle.

**Cycle:** if there's one, the fast one catches up with the slow one, because the distance gets smaller by one with each step. If there's none, it reaches the end.

```python
def middle(head):
    slow = fast = head
    while fast and fast.next: slow, fast = slow.next, fast.next.next
    return slow

def cycle_start(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:                                   # there's a cycle
            slow = head                                    # from the beginning and from the meeting point ...
            while slow is not fast: slow, fast = slow.next, fast.next
            return slow                                    # ... they meet at the entrance
    return None

ring = build([1, 2, 3, 4, 5]); third = ring.next.next; third.next.next.next = third
print(middle(build([1, 2, 3, 4, 5])).value, cycle_start(ring).value, cycle_start(build([1, 2])))

def reorder(head):
    """1 2 3 4 5 becomes 1 5 2 4 3: find the middle, reverse the second half, put them together."""
    mid = middle(head); second = reverse(mid.next); mid.next = None
    first = head
    while second:
        first.next, second.next, first, second = second, first.next, first.next, second.next
    return head

print(to_list(reorder(build([1, 2, 3, 4, 5]))))
```

```text
3 3 None
[1, 5, 2, 4, 3]
```

Compare nodes with `is` and not with `==`: it's about the same node and not the same value.

Why do they meet at the entrance? If the way to the entrance is `a` and the fast one has gone exactly one round more, then the way from the meeting point to the entrance is also `a` (plus whole rounds). That's worth proving once with paper.

The same trick finds the **duplicate number** in a list of n + 1 numbers from 1 to n, without additional memory: read each number as "next position".

```text
the middle                          a cycle

1 -> 2 -> 3 -> 4 -> 5               1 -> 2 -> 3 -> 4 -> 5
SF                                            ^         |
     S    F                                   +---------+
          S         F               in the circle, F comes one step closer
          ^ middle                  to S each time, until they meet
```

**How to read this diagram**

Two pointers begin at the same place. S goes one step at a time, and F goes two. There are two uses.

1. **On the left, the middle:** when F is at the end, S has gone exactly half as far. So it's in the middle, and you didn't have to know the length beforehand.
2. **On the right, a cycle:** the last node points back into the list. F never reaches an end. In the circle, it catches up with S by one step in each round, and at some point they meet.

If there's no cycle, F simply reaches `None`. So the two cases can be told apart reliably: either they meet, or F gets to the end.

It only needs two variables. You could also remember all the nodes in a set, but this costs O(n) memory, and that's exactly the follow-up question in an interview.

## 5. The LRU cache

*A cache with a limited size. `get` and `put` in O(1). If it's full, the one not used for the longest time goes out.*

A dictionary finds quickly, but doesn't know the order of use. A list knows the order, but searching and removing in the middle is O(n). **Together** they can do both: the dictionary points directly at the node in a **doubly** linked list, and a node that you hold can be taken out in O(1).

```mermaid
flowchart LR
    D["dictionary<br/>key -> node"] -.-> B
    D -.-> C
    O["oldest side"] <--> B["b"] <--> C["c"] <--> N["newest side"]
```

**How to read this diagram**

An LRU cache keeps the entries that were used most recently, and throws away the one that hasn't been used for the longest time. It needs two things at once.

1. **At the top, the dictionary:** it leads directly from a key to its node, in O(1). The dotted arrows show this.
2. **At the bottom, a list with arrows in both directions:** on the left is the oldest, and on the right the newest.

When `b` is read, the dictionary finds it at once. It's taken out of its place and attached on the right, next to "newest". For this, its two neighbours have to be connected with each other. That's why every node needs arrows in **both** directions.

If the cache is full, the one next to the "oldest side" is removed, here `b`.

Neither would be enough alone. The dictionary doesn't know the order, and the list can't find anything quickly.

```python
class Entry:
    def __init__(self, key=None, value=None): self.key, self.value, self.prev, self.next = key, value, None, None

class LRUCache:
    def __init__(self, capacity):
        self.capacity, self.entries = capacity, {}
        self.old, self.new = Entry(), Entry()              # two dummy nodes as edges
        self.old.next, self.new.prev = self.new, self.old

    def _remove(self, e): e.prev.next, e.next.prev = e.next, e.prev

    def _add_newest(self, e):
        e.prev, e.next = self.new.prev, self.new
        e.prev.next = e.next.prev = e

    def get(self, key):
        if key not in self.entries: return None
        e = self.entries[key]
        self._remove(e); self._add_newest(e)               # has just been used
        return e.value

    def put(self, key, value):
        if key in self.entries: self._remove(self.entries[key])
        self.entries[key] = e = Entry(key, value); self._add_newest(e)
        if len(self.entries) > self.capacity:
            oldest = self.old.next
            self._remove(oldest); del self.entries[oldest.key]     # that's why the node knows its key

c = LRUCache(2)
c.put("a", 1); c.put("b", 2); c.get("a"); c.put("c", 3)
print("a:", c.get("a"), "| b:", c.get("b"), "| c:", c.get("c"))
```

```text
a: 1 | b: None | c: 3
```

`b` flew out and not `a`, because `a` had been used in between. In everyday work, you take `functools.lru_cache` or `OrderedDict` with `move_to_end`. In an interview, say so first, and then ask whether you should build it by hand.

## 6. Merging k lists

Merging one after the other is O(n x k). In pairs, as in a tournament, it's O(n log k), because each element only goes through log k rounds. With a heap, equally so ([11: Heaps](../topic_04_trees_and_heaps/11_heaps.md)).

```python
def merge_all(lists):
    while len(lists) > 1:
        lists = [merge(lists[i], lists[i + 1] if i + 1 < len(lists) else None) for i in range(0, len(lists), 2)]
    return lists[0] if lists else None

print(to_list(merge_all([build([1, 4, 5]), build([1, 3, 4]), build([2, 6])])))
```

```text
[1, 1, 2, 3, 4, 4, 5, 6]
```

## 7. Practice problems

Eleven of the NeetCode 150:

| Problem | Level | Hint |
|---|---|---|
| [Reverse Linked List](https://leetcode.com/problems/reverse-linked-list/) | Easy | Remember the rest first |
| [Merge Two Sorted Lists](https://leetcode.com/problems/merge-two-sorted-lists/) | Easy | Dummy node |
| [Linked List Cycle](https://leetcode.com/problems/linked-list-cycle/) | Easy | Slow and fast |
| [Reorder List](https://leetcode.com/problems/reorder-list/) | Medium | Middle, reverse, put together |
| [Remove Nth Node From End](https://leetcode.com/problems/remove-nth-node-from-end-of-list/) | Medium | Two pointers with a distance |
| [Copy List with Random Pointer](https://leetcode.com/problems/copy-list-with-random-pointer/) | Medium | Dictionary: old node to new node |
| [Add Two Numbers](https://leetcode.com/problems/add-two-numbers/) | Medium | Carry over, also at the end |
| [Find the Duplicate Number](https://leetcode.com/problems/find-the-duplicate-number/) | Medium | Read numbers as arrows |
| [LRU Cache](https://leetcode.com/problems/lru-cache/) | Medium | Dictionary plus doubly linked |
| [Merge k Sorted Lists](https://leetcode.com/problems/merge-k-sorted-lists/) | Hard | In pairs or with a heap |
| [Reverse Nodes in k-Group](https://leetcode.com/problems/reverse-nodes-in-k-group/) | Hard | Check first whether k are left |

## How an AI Engineer uses this

Your service calculates embeddings for questions. 30% of the questions repeat themselves. A dictionary as a cache was there quickly, and after two weeks, the process used up 11 GB and was stopped by Kubernetes. No limit!

`functools.lru_cache` doesn't fit with `async` functions, and you'd like a TTL as well. So you write a small class with `OrderedDict` (inside: a doubly linked list), a limit of 50,000 entries, and a time per entry. 25 lines, 400 MB, hit rate still 28%.

Because you've built the LRU by hand once, you know why `move_to_end` is necessary in `get`. The colleague who'd forgotten that had built a cache that throws out the **most popular** questions, simply because they were asked first.

## Common mistakes

- Changing `node.next` before the rest has been remembered.
- Losing the head: return `dummy.next`, not `head`.
- `fast.next.next` without checking `fast` and `fast.next`.
- Forgetting to cut off the first half (`mid.next = None`): then there's a cycle.
- `==` instead of `is` with nodes.
- With LRU, not storing the key in the node.

## Interview questions with answers

**Question 1: Design an LRU cache with O(1) for get and put.**

**Answer:** I need two things: find quickly by key, and know quickly what was unused for the longest time. For finding, a dictionary. For the order, a doubly linked list, newest on one side and oldest on the other. The dictionary points directly at the nodes, so I can take one out of the middle and put it at the front in O(1). `put` over the limit removes the node at the old end, and deletes its key from the dictionary, that's why the node stores the key. Two dummy nodes at the edges avoid all the special cases. In Python, `OrderedDict` would do the same.

**Why it matters:** One of the most frequent tasks of all, and with AI jobs even more, because of caching.

**Real example:** An embedding cache in the process. Without the limit, it had filled the memory.

**Follow-up:** What about several threads? **Answer:** A lock around both methods, since even `get` changes the order. With a lot of traffic, divide it into several smaller caches by the hash of the key.

---

**Question 2: How do you recognise a cycle in a linked list, without additional memory?**

**Answer:** With two pointers, one step and two steps. If the fast one reaches the end, there's no cycle. If there is one, both get into it at some point, and from then on, the distance shrinks by one per step, so they surely meet. O(n) time, O(1) memory. If the entrance is also wanted, I put one at the beginning and let both take single steps: they meet at the entrance. The simple alternative is a set of visited nodes with O(n) memory.

**Why it matters:** The classic by Floyd. Mention the simple version with a set first.

**Real example:** An agent that calls the same tools in a cycle is the same question: is a state repeating itself?

**Follow-up:** Why can't the fast one jump over the slow one? **Answer:** The distance decreases by exactly 1 per step, so it reaches 0 at some point.

### More questions, short answers

1. **What's a dummy node good for?** The special case "head changes" disappears.
2. **List or linked list in Python?** Practically always a list or `deque`.
3. **Why doubly linked with LRU?** To remove a node, one has to know its predecessor.
4. **How do you find the middle?** Slow and fast.

## Quick revision

- Draw, remember the rest, then turn round.
- Head could change: dummy node.
- Slow and fast: middle, cycle.
- LRU = dictionary + doubly linked list.
- Edge cases: empty, one node, two nodes.

## Quick self-check

1. What happens when reversing without the line `rest = head.next`?
2. Which three building blocks make up "Reorder List"?
3. Why does the entry in the LRU cache store its key?

<details>
<summary>Answers</summary>

1. After turning the first arrow, the rest of the list is no longer reachable.
2. Find the middle, reverse, merge alternately.
3. When throwing out the oldest one, its entry has to be deleted from the dictionary too.

</details>

## Resources

- [NeetCode: linked list](https://neetcode.io/roadmap): videos for the eleven tasks
- [VisuAlgo: linked list](https://visualgo.net/en/list): watch each step
- [Python: OrderedDict](https://docs.python.org/3/library/collections.html#collections.OrderedDict): with an LRU recipe in the documentation

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Linked lists and recursion.

**Previous:** [6: Binary search](../topic_02_pointers_windows_stacks/06_binary_search.md) · **Next:** [8: Recursion](08_recursion.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_03_linked_lists_and_recursion/07_linked_lists.md)*
