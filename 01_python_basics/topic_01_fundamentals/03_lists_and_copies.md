# 3: Lists and copies

**[Topic 1: Fundamentals](../README.md#topic-1-fundamentals)** · **Sub-topic 3 of 19** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [2: Numbers and strings](02_numbers_and_strings.md) · **Next:** [4: Conditions and loops](04_conditions_and_loops.md)

---

## Overview

A list holds several values in a fixed order. That sounds simple, and the first half of this sub-topic is. The second half explains something that causes real bugs even in experienced teams: what happens when two names point to the same list.

**After this sub-topic you can**

- create, change, slice and sort lists
- predict what happens after `b = a`
- decide between an alias, a copy and a deep copy
- explain mutable and immutable, which is one of the most common Python interview questions

**Why an AI Engineer needs it:** the chat history is a list. The found documents are a list. An embedding is a list of numbers. If two users accidentally share one history list, one of them sees the messages of the other. That's not only a bug but also a data protection incident.

## 1. Several values in a fixed order

```python
models = ["small", "medium", "large"]
print(models[0])       # small
print(models[-1])      # large
print(models[:2])      # ['small', 'medium']
print(len(models))     # 3
```

Positions and slices work just as with strings. There's one big difference: a list **can** be changed.

```python
models.append("huge")         # add to the end
models.insert(0, "tiny")      # add at a position
models.remove("medium")       # remove by value
last = models.pop()           # take out the last one and keep it
print(models, last)           # ['tiny', 'small', 'large'] huge
```

Where do you need lists? A chat is a list of messages. A search returns a list of text passages. An embedding is a list of numbers. `results[:5]` gives you the five best hits.

## 2. append or extend?

```python
a = [1, 2]
a.append([3, 4])
print(a)          # [1, 2, [3, 4]]    one new element, which is itself a list

b = [1, 2]
b.extend([3, 4])
print(b)          # [1, 2, 3, 4]      two new elements
```

```text
a.append([3, 4])        [ 1 | 2 | [3, 4] ]     3 elements: the list went in as one thing
b.extend([3, 4])        [ 1 | 2 | 3 | 4 ]      4 elements: its contents went in one by one
```

**How to read this diagram**

Both lines begin with the list `[1, 2]` and are given the same `[3, 4]`. Count the elements at the end.

1. **`append` adds one element.** The list `[3, 4]` goes in as one thing, with its brackets. The result has 3 elements, and the last one is itself a list.
2. **`extend` unpacks it.** The 3 and the 4 go in one by one. The result has 4 elements.

In an AI application, you need both. A single new chat message goes in with `append`. A list of five search results that should be added to the results you already have goes in with `extend`.

**The usual mistake:** using `append` with a list. The error only appears later, when a loop suddenly gets a list instead of a text.

## 3. Calculating and sorting

```python
scores = [0.82, 0.91, 0.77]
print(sum(scores) / len(scores))          # 0.8333333333333334
print(max(scores), min(scores))           # 0.91 0.77
print(sorted(scores, reverse=True)[:2])   # [0.91, 0.82]   the best two
print(scores)                             # [0.82, 0.91, 0.77]   unchanged
```

There are two ways to sort, and mixing them up causes trouble:

- `sorted(scores)` gives you a **new** list and leaves the old one alone.
- `scores.sort()` changes the list **itself** and returns `None`.

So if you write `scores = scores.sort()`, your list is gone, and `scores` is `None`. As a rule of thumb: methods that change a list return nothing.

An empty list needs care. `sum([]) / len([])` is a division by zero, and `max([])` is an error as well. Always think about what happens if the search finds nothing.

## 4. Two names for the same list

This is the most important section of this sub-topic, because it explains bugs that you'd otherwise search for for hours.

```python
a = [3, 1, 2]
b = a
b.sort()
print(a)       # [1, 2, 3]    a has changed as well!
```

You might think that `b = a` makes a copy. It doesn't. The list exists **once** in memory, and now it has two names:

```mermaid
flowchart LR
    A["name a"] --> L["the list [1, 2, 3]"]
    B["name b"] --> L
    C["name c = a.copy()"] --> L2["a second list [1, 2, 3]"]
```

**How to read this diagram**

On the left are three names, and on the right are the two lists that really exist.

1. **`a` and `b`** point to the same list. `b = a` didn't copy anything. It only gave the list a second name.
2. **`c = a.copy()`** created a second list with the same numbers in it.

If you now write `b.append(4)`, the upper list changes. `print(a)` also shows the 4, because `a` is the same list. `c` still shows `[1, 2, 3]`.

It's like two shortcuts on your desktop that open the same file. If you change the file through one of them, you see the change through the other. `c` is a real copy of the file.

If you need a real copy, ask for one:

```python
c = a.copy()
c.append(99)
print(a)       # [1, 2, 3]    unchanged
```

**b = a gives two names for one list, a.copy() creates a second list:**

```text
b = a                                b = a.copy()

  a ---+                               a -----> [1, 2, 3]
       |
       +---> [1, 2, 3]
       |
  b ---+                               b -----> [1, 2, 3]

  one list, two names                  two separate lists
```

**How to read this diagram**

The left half shows `b = a`, and the right half `b = a.copy()`. Count the lists, not the names.

1. **On the left,** there's one list. The two lines from `a` and `b` meet at the same place. Whatever you do through `b`, you also see through `a`.
2. **On the right,** there are two lists. They look the same, but they lie in different places in memory. From now on, each one goes its own way.

A practical case: you want to add a system message to a chat before sending it, but the saved chat should stay as it is. Then you need the right version. With the left one, the system message would also end up in the saved chat.

## 5. Copies of lists within lists

`copy()` only copies the outer list. What's inside is still shared:

```python
import copy

batch = [["doc1", 120], ["doc2", 340]]
flat = batch.copy()
deep = copy.deepcopy(batch)

flat[0][1] = 0
print(batch)    # [['doc1', 0], ['doc2', 340]]     changed!
print(deep)     # [['doc1', 120], ['doc2', 340]]   safe
```

The first is called a **shallow copy**, the second a **deep copy**. This is a popular interview question.

**A shallow copy shares the inner dicts, a deep copy has its own:**

```text
b = a.copy()          (shallow)      b = copy.deepcopy(a)

  list a ---+                          list a -----> {"k": 1}
            |
            +---> {"k": 1}
            |
  list b ---+                          list b -----> {"k": 1}

  two lists, but the same dict         everything is separate
  is inside both of them
```

**How to read this diagram**

This time, there's a dict inside the list. Look at where the arrows to `{"k": 1}` come from.

1. **On the left, the shallow copy:** there are two lists, `list a` and `list b`. But the arrows of both lead to the same dict. Only the outer shell was copied. If you change `b[0]["k"] = 2`, you also see the 2 in `a`.
2. **On the right, the deep copy:** `copy.deepcopy(a)` also copies everything inside. Each list has its own dict. Now a change in one never affects the other.

This matters to you because chat messages are a list of dicts. If you want to shorten or change messages without touching the original, `.copy()` isn't enough.

Adding or removing an element is safe with a shallow copy. Only changes **inside** the elements are dangerous.

## 6. What can be changed, and what can't

| Can't be changed (immutable) | Can be changed (mutable) |
|---|---|
| `int`, `float`, `bool`, `str`, `tuple`, `None` | `list`, `dict`, `set` |

With a type that can't be changed, two names are never a problem, because nobody can change the value behind your back. With the others, you have to pay attention.

## 7. `==` or `is`?

```python
x = [1, 2]
y = [1, 2]
print(x == y)    # True    they have the same content
print(x is y)    # False   but they're two different lists
```

`==` compares the content. `is` asks whether it's the very same object. Use `is` only with `None`: `if answer is None:`.

```text
x ---> [1, 2]        x == y  True      the contents are the same
y ---> [1, 2]        x is y  False     but they're two lists

x ---+
     +---> [1, 2]    x == z  True
z ---+               x is z  True      after z = x: one list with two names
```

**How to read this diagram**

There are two situations. On the left are the arrows from the names to the lists, and on the right are the results of the two comparisons.

1. **Upper part:** `x` and `y` point to two different lists that have the same content. `==` compares the content, so `True`. `is` asks whether it's the same object, so `False`.
2. **Lower part:** after `z = x`, both names point to one list. Now both comparisons are `True`.

In daily work, you nearly always want `==`, because you're interested in the content. `is` is used for one thing above all: `if result is None`. There's only one `None` in the whole program, so the question "is it exactly this object?" is the right one.

## 8. Slices, step by step

A slice has up to three numbers: `[start:stop:step]`. Each of them can be left out.

```python
scores = [10, 20, 30, 40, 50]

print(scores[1:3])      # [20, 30]
print(scores[:2])       # [10, 20]
print(scores[-2:])      # [40, 50]
print(scores[::2])      # [10, 30, 50]
print(scores[::-1])     # [50, 40, 30, 20, 10]
print(scores[3:99])     # [40, 50]
```

- The start is included, the stop isn't. That's why `scores[:2]` gives exactly 2 elements.
- A slice never raises an error, even if the numbers go beyond the end. `scores[99]` does raise one.
- A slice is always a **new** list. `scores[:]` is therefore a short way to copy a list.

`messages[-10:]` keeps the last 10 messages of a chat. With this one expression, you prevent the history from getting longer and more expensive with every question.

## 9. Checking and finding in lists

```python
sources = ["hr.pdf", "it.pdf", "hr.pdf"]

print("it.pdf" in sources)        # True
print(sources.count("hr.pdf"))    # 2
print(sources.index("it.pdf"))    # 1
```

`index` raises a `ValueError` if the element doesn't exist, so check with `in` first. For a long list that you check very often, use a set instead. You'll learn about sets in [05: Dicts, tuples and sets](05_dicts_tuples_sets.md).

## How an AI Engineer uses this

A chat needs a system message that always stays, and a history that may not grow forever. This is the usual solution:

```python
system = {"role": "system", "content": "You are a helpful assistant."}
history = [{"role": "user", "content": f"question {n}"} for n in range(1, 8)]

to_send = [system] + history[-3:]

print(len(to_send))                 # 4
print(to_send[1]["content"])        # question 5
print(len(history))                 # 7
```

`[system] + history[-3:]` builds a **new** list, so the complete history stays untouched and can be saved in the database. If you had written `history = history[-3:]`, the older messages would be lost.

And here's the bug from the introduction, in its smallest form:

```python
template = [{"role": "system", "content": "You are helpful."}]

chat_a = template
chat_b = template
chat_a.append({"role": "user", "content": "my salary is ..."})
print(len(chat_b))                  # 2   user B sees the message of user A

chat_c = [{"role": "system", "content": "You are helpful."}]
chat_d = chat_c.copy()
chat_c.append({"role": "user", "content": "hello"})
print(len(chat_d))                  # 1   separated
```

## Common mistakes

- `scores = scores.sort()`, which leaves you with `None`.
- Expecting `b = a` to copy a list.
- Using `scores[99]` without knowing whether the list is that long.
- Copying a list of dicts with `.copy()` and then changing a value **inside** one of the dicts. The dicts are still shared.
- Creating a list of lists with `[[]] * 3`. That's three times the same inner list. Write `[[] for _ in range(3)]`.
- Writing `reverse= True`. Arguments with a name are written without spaces: `reverse=True`.

## Interview questions with answers

**Question 1: What's the difference between mutable and immutable types, and why does it matter?**

**Answer:** Mutable objects, such as lists, dicts and sets, can be changed after they've been created. Immutable ones, such as strings, numbers and tuples, can't. Every "change" creates a new object.

**Why it matters:** if two variables refer to the same list, a change through one is visible through the other. And only immutable values can be keys in a dict.

**Real example:** you keep a list with the default messages of a chatbot and assign it to each new chat without copying it. After the first user's message, all other users see it in their history. The fix is a copy for every chat.

**Follow-up:** Can a tuple contain a list? **Answer:** Yes. The tuple always refers to the same list, but the list itself can still be changed. Such a tuple can't be used as a dict key.

---

**Question 2: What's the difference between `==` and `is`?**

**Answer:** `==` checks whether two objects have the same value. `is` checks whether they're the same object in memory.

**Why it matters:** `is` sometimes seems to work with small numbers and short texts, because Python reuses those objects internally. The code then works in the test and fails with other values.

**Real example:** `if status is 200` is wrong. Python even warns about it. The right way is `if status == 200`.

**Follow-up:** When is `is` right? **Answer:** For `None`, because it exists only once: `if value is None`.

---

**Question 3: Shallow copy or deep copy?**

**Answer:** A shallow copy (`list.copy()`) creates a new outer list, but the elements in it are the same objects. A deep copy (`copy.deepcopy`) also copies everything inside.

**Why it matters:** chat messages are a list of dicts. After a shallow copy, changing the text of a message also changes the original.

**Follow-up:** Why not always use deepcopy? **Answer:** It's slower and needs more memory. Often it's better to create a new object with the change instead of changing the old one.

## Quick revision

| Code | Result |
|---|---|
| `b = a` | A second name for the same list |
| `b = a.copy()` or `a[:]` | A new outer list, but the elements inside are shared |
| `b = copy.deepcopy(a)` | Everything is new, on all levels |
| `sorted(a)` | A new sorted list |
| `a.sort()` | Changes `a` and returns `None` |
| `a.append(x)` | One element more |
| `a.extend(xs)` | All the elements of `xs` are added |

**Which copy do I need?**

```mermaid
flowchart TB
    A{"Should changes show up<br/>under both names?"} -->|"yes"| B["b = a<br/>no copy, the same list"]
    A -->|"no"| C{"Are there lists or dicts<br/>inside the list?"}
    C -->|"no"| D["a.copy() or a[:]<br/>a shallow copy is enough"]
    C -->|"yes"| E["copy.deepcopy(a)<br/>the inner ones are copied too"]
```

**How to read this diagram**

You have a list and want to work with it under a second name. Answer the questions from top to bottom.

1. **Should changes show up under both names?** If yes, `b = a` is enough. Nothing is copied.
2. **If not: are there lists or dicts inside the list?** If there are only numbers, texts or truth values in it, a shallow copy is enough, so `a.copy()` or `a[:]`.
3. **If there are:** take `copy.deepcopy(a)`. The inner ones are copied too.

Two examples: a list of file names is copied with `a.copy()`. A list of chat messages, each of which is a dict, is copied with `deepcopy` if you want to change the messages.

Don't use `deepcopy` everywhere just to be safe. With large data, it takes a noticeable amount of time and memory.

## Quick self-check

1. `a = [3, 1, 2]; b = a; b.sort()`. What is `a`?
2. What does `scores.sort()` return?
3. What does `[1, 2, 3][5:]` give?
4. You copy a list of dicts with `.copy()` and change a value in the first dict. Does the original change?

<details>
<summary>Answers</summary>

1. `[1, 2, 3]`. `b = a` doesn't copy, both names belong to the same list.
2. `None`. It changes the list itself.
3. An empty list. Slices don't raise an error.
4. Yes. The outer list is new, but the dicts inside are the same objects.

</details>

## Resources

- [Lists in the official tutorial](https://docs.python.org/3/tutorial/datastructures.html#more-on-lists): all the list methods
- [copy: shallow and deep copy](https://docs.python.org/3/library/copy.html): the official explanation
- [Sorting techniques](https://docs.python.org/3/howto/sorting.html): `key`, `reverse` and sorting by several values
- [Python Tutor](https://pythontutor.com/): shows names and objects as a picture while the code runs step by step

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Fundamentals.

**Previous:** [2: Numbers and strings](02_numbers_and_strings.md) · **Next:** [4: Conditions and loops](04_conditions_and_loops.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_01_fundamentals/03_lists_and_copies.md)*
