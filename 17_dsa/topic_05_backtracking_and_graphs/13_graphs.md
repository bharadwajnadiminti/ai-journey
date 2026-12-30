# 13: Graphs

**[Topic 5: Backtracking and graphs](../README.md#topic-5-backtracking-and-graphs)** · **Sub-topic 13 of 16** · [All topics](../README.md) · [Exercises for Topic 5](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [12: Backtracking](12_backtracking.md) · **Next:** [14: Dynamic programming](../topic_06_dynamic_programming_and_greedy/14_dynamic_programming.md)

---

## Overview

A graph consists of nodes and connections. A tree is a graph without cycles. Many tasks **are** graphs without saying so: a grid with islands, courses with prerequisites, words that differ by one letter. In this sub-topic, you learn to recognise them, and the five tools that solve nearly everything.

**After this sub-topic you can**

- turn a task into a graph
- use DFS and BFS, and choose between them
- sort dependencies and recognise cycles
- find groups with union-find
- find the cheapest way with Dijkstra

**Why an AI Engineer needs it:** LangGraph, pipelines with dependencies, knowledge graphs, the HNSW index of vector databases, imports between files: all graphs. In interviews, the group with the most tasks.

## 1. Representing it

```python
from collections import defaultdict, deque

edges = [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"), ("e", "f")]
graph = defaultdict(list)
for x, y in edges: graph[x].append(y); graph[y].append(x)           # both directions = undirected
print(dict(graph))
```

```text
{'a': ['b', 'c'], 'b': ['a', 'd'], 'c': ['a', 'd'], 'd': ['b', 'c'], 'e': ['f'], 'f': ['e']}
```

This is called an **adjacency list**: for each node, its neighbours. V is the number of nodes, E that of the edges. DFS and BFS need O(V + E): each node once, each edge at most twice.

**Three questions for each task:** What's a node? What's a connection? Is it directed or not, with or without weights?

```mermaid
flowchart LR
    a((a)) --- b((b))
    a --- c((c))
    b --- d((d))
    c --- d
    e((e)) --- f((f))
```

**How to read this diagram**

The circles are nodes, and the lines are edges. There are no arrows, so you can go in both directions.

1. **`a` is connected to `b` and `c`.**
2. **`b` and `c` both lead to `d`.** So there are two ways from `a` to `d`, and you can walk in a circle.
3. **`e` and `f`** are only connected to each other.

`e` and `f` can't be reached from `a`: the graph has two connected parts.

This little graph contains the two traps you have to think of in every graph task. Because of the circle, you need a set `seen`. Otherwise, your program runs round and round for ever. And because of the second part, it isn't enough to begin at `a`. If you have to visit everything, you have to begin at each node that hasn't been seen yet.

`e` and `f` can't be reached from `a`: the graph has two connected parts.

## 2. DFS and BFS

```mermaid
flowchart LR
    subgraph DFS["DFS: into the depth"]
        A1((1)) --> B1((2)) --> C1((3))
        A1 --> D1((4))
    end
    subgraph BFS["BFS: in rings"]
        A2((1)) --> B2((2)) --> C2((4))
        A2 --> D2((3))
    end
```

**How to read this diagram**

Both boxes show the same graph with four nodes. The numbers say in which order they're visited.

1. **DFS, depth-first:** from 1 to 2, and from there straight on to 3, as far as it goes. Only then does it go back and take 4. It works like finding your way through a maze: follow a path to the end, then turn round.
2. **BFS, in rings:** first 1, then all the direct neighbours, 2 and 3. Only after that comes 4, which is two steps away. It works like a wave in water.

BFS therefore always finds the **shortest** way, because everything that's nearer comes earlier. DFS is often shorter to write, because recursion does the work.

In the code, there's only one difference: BFS uses a queue (`popleft`), and DFS uses a stack or recursion.

```python
def dfs(graph, start):
    seen, stack, order = {start}, [start], []
    while stack:
        node = stack.pop(); order.append(node)
        for n in graph[node]:
            if n not in seen: seen.add(n); stack.append(n)
    return order

def distances(graph, start):
    """BFS: fewest steps from the start to each node."""
    dist, queue = {start: 0}, deque([start])
    while queue:
        node = queue.popleft()
        for n in graph[node]:
            if n not in dist: dist[n] = dist[node] + 1; queue.append(n)
    return dist

def components(graph):
    seen, groups = set(), []
    for node in list(graph):
        if node not in seen: group = dfs(graph, node); seen.update(group); groups.append(sorted(group))
    return groups

print(dfs(graph, "a"), distances(graph, "a"), components(graph))
```

```text
['a', 'c', 'd', 'b'] {'a': 0, 'b': 1, 'c': 1, 'd': 2} [['a', 'b', 'c', 'd'], ['e', 'f']]
```

- **`seen` is compulsory.** Graphs have cycles, and without it, one runs in circles forever.
- Mark when **putting in**, not when taking out, otherwise a node is in the queue several times.
- **BFS finds the shortest way**, if all the edges count the same. DFS doesn't.

## 3. A grid is a graph

*How many islands?* Node: a field with land. Connection: neighbours above, below, left, right. An island is a connected group. So: from each piece of land not yet visited, sink the whole island and count 1.

```python
STEPS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def islands(grid):
    land = {(r, c) for r, row in enumerate(grid) for c, x in enumerate(row) if x == "1"}
    sizes = []
    while land:
        stack, size = [land.pop()], 0
        while stack:
            r, c = stack.pop(); size += 1
            for dr, dc in STEPS:
                n = (r + dr, c + dc)
                if n in land: land.remove(n); stack.append(n)
        sizes.append(size)
    return len(sizes), max(sizes, default=0)

print(islands(["11000", "11000", "00100", "00011"]))
```

```text
(3, 4)
```

**Several starting points at once.** *Rotten oranges infect their neighbours every minute. When are all rotten?* All the rotten ones are in the queue at the beginning, and then BFS as usual:

```python
def minutes_until_rotten(grid):
    fresh = {(r, c) for r, row in enumerate(grid) for c, x in enumerate(row) if x == 1}
    queue = deque((r, c, 0) for r, row in enumerate(grid) for c, x in enumerate(row) if x == 2)
    t = 0
    while queue:
        r, c, t = queue.popleft()
        for dr, dc in STEPS:
            n = (r + dr, c + dc)
            if n in fresh: fresh.remove(n); queue.append((*n, t + 1))
    return -1 if fresh else t

print(minutes_until_rotten([[2, 1, 1], [1, 1, 0], [0, 1, 1]]), minutes_until_rotten([[2, 1, 1], [0, 1, 1], [1, 0, 1]]))
```

```text
4 -1
```

**Think backwards.** With "from which fields does water reach both oceans?" and "which regions are surrounded?", it's much easier to start from the **edge** and to look at what can be reached from there.

## 4. Dependencies: topological sorting

*Courses with prerequisites: is there an order, and which one?* Node: course. Directed edge: "comes before". An order exists precisely if there's no cycle.

**Kahn's method**: count for each one how many prerequisites are still open. Whatever has 0 can be done now. Tick it off, and with its successors, the number goes down.

```python
def order(tasks, before):
    """before: pairs (first, afterwards)"""
    after, open_count = defaultdict(list), {t: 0 for t in tasks}
    for a, b in before: after[a].append(b); open_count[b] += 1
    ready, result = deque(t for t in tasks if not open_count[t]), []
    while ready:
        t = ready.popleft(); result.append(t)
        for n in after[t]:
            open_count[n] -= 1
            if not open_count[n]: ready.append(n)
    return result if len(result) == len(open_count) else None              # something's left over: a cycle

print(order(["load", "chunk", "embed", "index", "eval"], [("load", "chunk"), ("chunk", "embed"), ("embed", "index"), ("index", "eval")]))
print(order(["a", "b", "c"], [("a", "b"), ("b", "c"), ("c", "a")]))
```

```text
['load', 'chunk', 'embed', 'index', 'eval']
None
```

Everything that's `ready` at the same time could also run **in parallel**. Build tools, Airflow and LangGraph work in this way. In Python, there's `graphlib.TopologicalSorter`.

```text
still open        load   chunk   embed   index   eval
at the start       0       1       1       1      1        ready: load
load done          -       0       1       1      1        ready: chunk
chunk done         -       -       0       1      1        ready: embed
...
with a cycle a, b, c: everyone has 1 open, nobody ever becomes ready
```

**How to read this diagram**

There are five steps with dependencies: load, chunk, embed, index, eval. The number says how many predecessors a step is still waiting for.

1. **At the start:** only `load` has a 0. It can begin.
2. **`load` is done:** the number of `chunk` goes down to 0. Now it's ready.
3. **`chunk` is done:** `embed` is ready.
4. **And so on,** until everything is done.

The rule is always the same: take a step with 0, do it, and reduce the number of everyone who was waiting for it.

**The last line** shows how you recognise an error: with a cycle, each one is waiting for another. Nobody ever reaches 0. So if steps are left at the end, there's a circle. Tools such as Airflow or `docker compose` work out their order in this way.

## 5. Union-find

*Connections come one after the other. Which ones belong together, and which connection closes a cycle?* Each group has a representative. Two operations: find the representative, and unite two groups.

```python
class Groups:
    def __init__(self, items): self.parent, self.size = {x: x for x in items}, {x: 1 for x in items}
    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]                   # shorten the way
            x = self.parent[x]
        return x
    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b: return False                                            # already together: this edge closes a cycle
        if self.size[a] < self.size[b]: a, b = b, a
        self.parent[b] = a; self.size[a] += self.size[b]; return True

def redundant(edges):
    g = Groups({x for e in edges for x in e})
    return next((e for e in edges if not g.union(*e)), None)

print(redundant([(1, 2), (1, 3), (2, 3)]), redundant([(1, 2), (2, 3), (3, 4), (1, 4), (1, 5)]))
```

```text
(2, 3) (1, 4)
```

Practically O(1) per operation. With this, one also gets the **cheapest network that connects everything** (minimum spanning tree, by Kruskal): sort edges by price, and take each one that unites two groups.

```text
edges (1,2), (2,3), (3,4), (1,4)

start          1    2    3    4            four groups
(1,2)          1-2       3    4            put together
(2,3)          1-2-3          4            put together
(3,4)          1-2-3-4                     put together
(1,4)          both in the same group already: this edge closes a cycle
```

**How to read this diagram**

Four people don't know each other at first, and each line introduces two of them. Read it from top to bottom.

1. **Start:** four groups with one member each.
2. **(1,2):** the two get into one group.
3. **(2,3):** 3 joins them.
4. **(3,4):** now everyone's together.
5. **(1,4):** both are already in the same group. This edge isn't needed for the connection. It closes a circle.

The question is always the same: do the two already belong together? If not, put them together. If yes, you've found a circle.

Internally, each group has a representative. "The same group?" then means "do both have the same representative?". That's nearly O(1), even with a million nodes.

## 6. Dijkstra: the cheapest way

With weights, "fewest steps" isn't "cheapest". So a **heap** instead of a queue: always continue with the node that's the cheapest to reach so far.

```python
import heapq

def cheapest(graph, start):
    cost, heap = {}, [(0, start)]
    while heap:
        d, node = heapq.heappop(heap)
        if node in cost: continue                                          # there was already a cheaper way
        cost[node] = d
        for n, w in graph.get(node, []):
            if n not in cost: heapq.heappush(heap, (d + w, n))
    return cost

network = {"a": [("b", 4), ("c", 1)], "c": [("b", 2), ("d", 7)], "b": [("d", 1)]}
print(cheapest(network, "a"))
```

```text
{'a': 0, 'c': 1, 'b': 3, 'd': 4}
```

| Taken out | Costs | Put in |
|---|---|---|
| a | 0 | b: 4, c: 1 |
| c | 1 | b: 3, d: 8 |
| b | 3 | d: 4 |
| d | 4 | |

The way straight to b costs 4, via c only 3. O(E log V). **Condition: no negative weights**, because what's been taken out once counts as final. With negative ones, or with "at most k stops": **Bellman-Ford**, which goes through all the edges round by round:

```python
def cheapest_with_stops(flights, start, goal, stops):
    cost = {start: 0}
    for _ in range(stops + 1):
        new = dict(cost)                                                   # only use results of the previous round
        for a, b, price in flights:
            if a in cost and cost[a] + price < new.get(b, float("inf")): new[b] = cost[a] + price
        cost = new
    return cost.get(goal, -1)

flights = [("DEL", "BOM", 100), ("BOM", "BLR", 100), ("DEL", "BLR", 500), ("BLR", "MAA", 100)]
print(cheapest_with_stops(flights, "DEL", "BLR", 1), cheapest_with_stops(flights, "DEL", "BLR", 0))
```

```text
200 500
```

```mermaid
flowchart LR
    a(("a<br/>0")) -->|"4"| b(("b<br/>3"))
    a ==>|"1"| c(("c<br/>1"))
    c ==>|"2"| b
    c -->|"7"| d(("d<br/>4"))
    b ==>|"1"| d
```

**How to read this diagram**

You want to get from `a` to `d` as cheaply as possible. The numbers on the arrows are the costs, and the number in the circle is the final cost from `a`.

1. **From `a`,** `c` costs 1 and `b` costs 4. The cheapest is `c`, so it's final.
2. **From `c`,** you get to `b` for 1 + 2 = 3. That's better than 4, so it's improved. `d` would cost 1 + 7 = 8.
3. **Now `b` with 3** is the cheapest and becomes final. From there to `d`: 3 + 1 = 4. That's better than 8.
4. **`d` is final** with 4.

Thick arrows are the cheapest ways. The direct way isn't always the cheapest: from `a` to `b`, the detour through `c` is better.

In each round, the cheapest node that isn't final yet is taken. A heap finds it quickly. This only works if no costs are negative.

## 7. Hidden graphs

*From "hit" to "cog", one letter each time, only via words in the list. How many steps?* Node: word. Edge: one letter different. "Fewest steps": BFS.

```python
def word_ladder(start, goal, words):
    words, queue = set(words), deque([(start, 1)])
    while queue:
        word, steps = queue.popleft()
        if word == goal: return steps
        for i in range(len(word)):
            for c in "abcdefghijklmnopqrstuvwxyz":
                n = word[:i] + c + word[i + 1:]
                if n in words: words.remove(n); queue.append((n, steps + 1))
    return 0

print(word_ladder("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]))
```

```text
5
```

The neighbours aren't in a list, but are generated. That's the case with many hard tasks: states of a game, positions of a lock.

## 8. Which tool?

| Question | Tool |
|---|---|
| Can it be reached? Groups? | DFS or BFS |
| Fewest steps | BFS |
| Order with dependencies, is there a cycle? | Topological sorting |
| Connections arrive one after the other | Union-find |
| Cheapest way, weights >= 0 | Dijkstra |
| Limited number of steps, negative weights | Bellman-Ford |
| Connect everything as cheaply as possible | Kruskal or Prim |

```mermaid
flowchart TB
    A{"Do the edges have weights?"} -->|"no"| B{"What's wanted?"}
    B -->|"fewest steps"| C["BFS"]
    B -->|"reachable, groups"| D["DFS or BFS"]
    B -->|"an order"| E["topological sorting"]
    A -->|"yes"| F{"negative ones?"}
    F -->|"no"| G["Dijkstra"]
    F -->|"yes"| H["Bellman-Ford"]
```

**How to read this diagram**

Start at the top. The first question is whether the edges have weights, for example costs, distances or durations.

1. **No weights, fewest steps:** BFS.
2. **No weights, is it reachable or how many groups are there:** DFS or BFS, whichever you prefer.
3. **No weights, an order with dependencies:** topological sorting.
4. **With weights, none negative:** Dijkstra.
5. **With negative weights:** Bellman-Ford. This is rare.

A frequent mistake is to use DFS for "the shortest way". It finds **some** way, but not the shortest one. And another is to use BFS although there are weights: the way with the fewest steps isn't necessarily the cheapest one.

So always say which question you're answering before you say the name of the method.

## 9. Practice problems

Nineteen of the NeetCode 150, first the basics:

| Problem | Level | Hint |
|---|---|---|
| [Number of Islands](https://leetcode.com/problems/number-of-islands/) | Medium | Sink and count |
| [Max Area of Island](https://leetcode.com/problems/max-area-of-island/) | Medium | Count the size as well |
| [Clone Graph](https://leetcode.com/problems/clone-graph/) | Medium | Dictionary from old to new |
| [Walls and Gates](https://leetcode.com/problems/walls-and-gates/) | Medium | BFS from all the gates at once |
| [Rotting Oranges](https://leetcode.com/problems/rotting-oranges/) | Medium | BFS from all the rotten ones |
| [Pacific Atlantic Water Flow](https://leetcode.com/problems/pacific-atlantic-water-flow/) | Medium | Backwards from the edge |
| [Surrounded Regions](https://leetcode.com/problems/surrounded-regions/) | Medium | Mark from the edge |
| [Course Schedule](https://leetcode.com/problems/course-schedule/) | Medium | Is there a cycle? |
| [Course Schedule II](https://leetcode.com/problems/course-schedule-ii/) | Medium | Kahn |
| [Graph Valid Tree](https://leetcode.com/problems/graph-valid-tree/) | Medium | n - 1 edges and connected |
| [Number of Connected Components](https://leetcode.com/problems/number-of-connected-components-in-an-undirected-graph/) | Medium | DFS or union-find |
| [Redundant Connection](https://leetcode.com/problems/redundant-connection/) | Medium | Union-find |
| [Word Ladder](https://leetcode.com/problems/word-ladder/) | Hard | BFS over words |

Advanced:

| Problem | Level | Hint |
|---|---|---|
| [Network Delay Time](https://leetcode.com/problems/network-delay-time/) | Medium | Dijkstra, then the maximum |
| [Reconstruct Itinerary](https://leetcode.com/problems/reconstruct-itinerary/) | Hard | DFS, write down when returning |
| [Min Cost to Connect All Points](https://leetcode.com/problems/min-cost-to-connect-all-points/) | Medium | Prim or Kruskal |
| [Swim in Rising Water](https://leetcode.com/problems/swim-in-rising-water/) | Hard | Dijkstra with a maximum instead of a sum |
| [Alien Dictionary](https://leetcode.com/problems/alien-dictionary/) | Hard | First different letter is an edge |
| [Cheapest Flights Within K Stops](https://leetcode.com/problems/cheapest-flights-within-k-stops/) | Medium | Bellman-Ford with rounds |

## How an AI Engineer uses this

**Vector search is a walk through a graph.** In HNSW, every vector is connected to a few near ones. One goes from neighbour to neighbour, always closer to the question. In a small form, that's 15 lines with a heap:

```python
import numpy as np

rng = np.random.default_rng(0)
X = rng.normal(size=(3_000, 16)); X /= np.linalg.norm(X, axis=1, keepdims=True)
sims = X @ X.T
near = np.argsort(-sims, axis=1)[:, 1:13]                                 # 12 neighbours each
links = defaultdict(set)
for i, row in enumerate(near):
    for j in row: links[i].add(int(j)); links[int(j)].add(i)

def search(q, k=5, width=60, start=0):
    looked = {start}; heap = [(-float(X[start] @ q), start)]; best = [(float(X[start] @ q), start)]
    while heap:
        s, node = heapq.heappop(heap)
        if len(best) == width and -s < best[0][0]: break                  # everything that's left is worse
        for n in links[node]:
            if n in looked: continue
            looked.add(n); score = float(X[n] @ q)
            if len(best) < width or score > best[0][0]:
                heapq.heappush(heap, (-score, n)); heapq.heappush(best, (score, n))
                if len(best) > width: heapq.heappop(best)
    return [n for _, n in heapq.nlargest(k, best)], len(looked)

hits = looked = 0
for q in rng.normal(size=(50, 16)):
    found, n = search(q); looked += n; hits += len(set(found) & set(np.argsort(-(X @ q))[:5].tolist()))
print(f"recall@5 {hits / 250:.0%}, looked at {looked / 50:.0f} of 3,000 vectors on average")
```

```text
recall@5 100%, looked at 513 of 3,000 vectors on average
```

`width` is the famous `ef_search`: larger means more exact and slower ([Vector databases](../../07_rag/topic_01_retrieval_basics/04_vector_databases.md)). Two heaps, a set, a graph: everything from this subject.

**Pipelines:** your evaluation has 14 steps with dependencies. With `graphlib`, all those that are ready run at the same time, 11 minutes become 4. And if somebody builds in a cycle, there's a clear error, instead of a process that waits forever.

## Common mistakes

- Forgetting `seen`, or only marking when taking out.
- DFS for the shortest way.
- Only starting from node 0, although the graph has several parts.
- With directed graphs, using "visited" as proof of a cycle: two ways to the same node aren't a cycle.
- Dijkstra with negative weights.
- Testing the grid limits with `grid[-1]`: Python takes the last row without an error!
- Isolated nodes that aren't in any edge.

## Interview questions with answers

**Question 1: How do you find out whether tasks with dependencies can be carried out?**

**Answer:** It's a directed graph, and it works precisely if there's no cycle. With Kahn's method, I count the open prerequisites for each task, begin with those that have none, and reduce the number for their successors. If all the tasks come up, the order is my answer. If some are left over, they're in a cycle or depend on one. O(V + E). Alternative: DFS with three states (unvisited, in progress, finished). If I meet a node that's in progress, there's a cycle.

**Why it matters:** One of the most frequent graph tasks, and with a direct use in every pipeline.

**Real example:** Everything that's ready at the same time runs in parallel: our eval pipeline went from 11 to 4 minutes.

**Follow-up:** Is the order unique? **Answer:** Only if exactly one task is ready at each point in time.

---

**Question 2: When BFS, when Dijkstra?**

**Answer:** BFS if every edge costs the same: then the first arrival is the shortest. Dijkstra with different, non-negative costs: instead of the queue, I use a heap, sorted by costs so far. BFS is O(V + E), Dijkstra O(E log V). With costs of only 0 and 1, a deque is enough: 0 to the front, 1 to the back. With negative weights, Bellman-Ford.

**Why it matters:** They're checking whether you know the conditions, not just the names.

**Real example:** Fewest hops between two people: BFS. Quickest way through data centres with different latencies: Dijkstra.

**Follow-up:** What's A*? **Answer:** Dijkstra plus an estimate of how far it still is to the goal. If the estimate is never too high, the result stays optimal, and it visits fewer nodes.

### More questions, short answers

1. **Adjacency list or matrix?** List with few edges, matrix with very many or for a quick "is there an edge?".
2. **How many edges does a tree with n nodes have?** n - 1.
3. **What does union-find do?** Unites groups and says whether two belong together, practically in O(1).
4. **Complexity of islands?** O(rows x columns).

## Quick revision

- What's a node, what's an edge?
- `seen`, marked when putting in.
- Fewest steps: BFS. Cheapest: Dijkstra. Order: Kahn. Groups: union-find.
- Several starting points: all in the queue.
- Think backwards from the edge.

## Quick self-check

1. "Fewest moves of a knight from A to B on a chessboard": which tool?
2. Tasks a -> b, a -> c, b -> d, c -> d: is there a cycle? Which can run in parallel?
3. Why does Dijkstra fail with negative weights?

<details>
<summary>Answers</summary>

1. BFS. Nodes are fields, edges are moves.
2. No. b and c.
3. A node taken out counts as final, but a later negative edge could make it cheaper.

</details>

## Resources

- [NeetCode: graphs](https://neetcode.io/roadmap): videos for all the tasks
- [Red Blob Games: introduction to A*](https://www.redblobgames.com/pathfinding/a-star/introduction.html): interactive, wonderfully explained
- [Python: graphlib](https://docs.python.org/3/library/graphlib.html): topological sorting, ready-made

---

**Practise:** [the exercises for Topic 5](exercises/tasks.md) cover all the sub-topics of Backtracking and graphs.

**Previous:** [12: Backtracking](12_backtracking.md) · **Next:** [14: Dynamic programming](../topic_06_dynamic_programming_and_greedy/14_dynamic_programming.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2017_dsa/topic_05_backtracking_and_graphs/13_graphs.md)*
