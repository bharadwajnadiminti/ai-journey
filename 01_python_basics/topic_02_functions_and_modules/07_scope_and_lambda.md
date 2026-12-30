# 7: Scope, lambda and functions as values

**[Topic 2: Functions and modules](../README.md#topic-2-functions-and-modules)** · **Sub-topic 7 of 19** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [6: Functions and arguments](06_functions_and_arguments.md) · **Next:** [8: Modules and packages](08_modules_and_packages.md)

---

## Overview

Two questions are answered here. First: where is a variable name valid, and why does a function sometimes not see it? Second: what does it mean that functions are values, which you can store in a dict and hand to other functions? The second idea is the core of every AI agent.

**After this sub-topic you can**

- say in which order Python looks for a name (LEGB)
- explain and repair an `UnboundLocalError`
- sort and filter with `lambda`
- call a function whose name a model has chosen

**Why an AI Engineer needs it:** when a model wants to use a tool, it sends back the **name** of the tool as text. Your program looks up this name in a dict and calls the function that it finds there. Without functions as values, that wouldn't be possible.

## 1. Local and global

```python
def calculate():
    secret = 42
    return secret

print(calculate())     # 42
# print(secret)        -> NameError: name 'secret' is not defined
```

Variables in a function exist only there and only during the call. This is an advantage. You can use the name `text` in ten functions without them getting in each other's way. What the function needs goes in through the parameters, and what it produces comes out through `return`.

## 2. Where Python looks for a name

If a function uses a name, Python searches in four places, in this order. The first letters make up the word **LEGB**:

```mermaid
flowchart LR
    L["Local<br/>in this function"] --> E["Enclosing<br/>in the function around it"] --> G["Global<br/>at the top level of the file"] --> B["Built-in<br/>len, print, sum"] --> X["not found: NameError"]
```

**How to read this diagram**

You use a name in a function, for example `count`. Python looks for it from left to right in four places and takes the first one it finds.

1. **Local:** in the function itself, so its parameters and the variables that are created in it.
2. **Enclosing:** in the function around it, if one function is inside another.
3. **Global:** at the top level of the file.
4. **Built-in:** the names that Python brings along, such as `len`, `print` and `sum`.
5. **If it's nowhere,** you get a `NameError`.

The first letters give **LEGB**, and that's how it's asked in interviews.

It also explains a common mistake: if you call a variable `list` or `sum`, Python finds yours first and no longer reaches the built-in one. Then `sum(numbers)` suddenly fails with "'int' object is not callable".

```python
model = "global"

def outer():
    model = "outer"
    def inner():
        return model
    return inner()

print(outer())     # outer
print(model)       # global
```

This also explains why you shouldn't name a variable `sum`. Python finds yours first and no longer gets to the built-in function:

```python
sum = 10
try:
    sum([1, 2])
except TypeError as error:
    print(error)         # 'int' object is not callable
del sum                  # the original is back
print(sum([1, 2]))       # 3
```

## 3. The error that confuses everybody once

```python
counter = 0

def count():
    counter = counter + 1
    return counter

try:
    count()
except UnboundLocalError as error:
    print("Error:", type(error).__name__)     # Error: UnboundLocalError
```

As soon as a function assigns a value to a name anywhere, Python treats this name as local in the **whole** function. Here, the right side wants to read a local `counter` that doesn't have a value yet.

There's the keyword `global`, which would make this work. But then the function changes something outside that you can't see in the call. Better: pass the value in, return the new one.

Values at the top of the file that never change are fine. They're written in capital letters: `MAX_RETRIES = 3`.

## 4. nonlocal: changing a name in the function around it

`global` refers to the top level of the file. If the name belongs to the function around yours, the word is `nonlocal`:

```python
def make_counter():
    count = 0
    def next_number():
        nonlocal count
        count += 1
        return count
    return next_number

next_request = make_counter()
print(next_request())      # 1
print(next_request())      # 2

other = make_counter()
print(other())             # 1
```

`next_number` remembers `count`, even though `make_counter` finished long ago. A function that remembers variables from its surroundings is called a **closure**. Each call of `make_counter` creates its own `count`, which is why `other` starts at 1 again. Closures are the basis of decorators, and you'll see them in detail in [Decorators](../../03_professional_python/topic_01_advanced_python/02_decorators.md).

You only need `nonlocal` if you **assign** a new value. For reading, or for `items.append(...)`, it isn't necessary.

**Which word do I need to change a name?**

```mermaid
flowchart TB
    A{"Where does the name live?"} -->|"in this function"| B["nothing special:<br/>count = count + 1"]
    A -->|"in the function around it"| C["nonlocal count"]
    A -->|"at the top of the file"| D["global count<br/>better: pass it in and return it"]
```

**How to read this diagram**

You want to **change** a name inside a function, so `count = count + 1`. The question is only where this name lives.

1. **In this function:** you don't need anything special.
2. **In the function around it:** write `nonlocal count` first. Without it, Python would create a new local variable, and you'd get an `UnboundLocalError`.
3. **At the top of the file:** `global count` would work. But it's better to pass the value in and return the new one.

Why is `global` avoided? If ten functions can change the same variable, you can't tell from the code which of them did it. In a web service with many users at the same time, they'd even change each other's values.

**Remember:** for **reading**, you need neither of the two words. Only for assigning a new value.

## 5. Passing a function to another one

A function is an object like a number or a text. You can store it under another name, put it into a dict and pass it on. Without brackets, you mean the function itself, with brackets you call it.

```python
def shout(text):
    return text.upper()

def apply(function, text):
    return function(text)

print(apply(shout, "hello"))      # HELLO
```

You need this most often for sorting. `key` receives a function that says **by what** to sort:

```python
hits = [("hr.pdf", 0.75), ("it.pdf", 0.91), ("faq.pdf", 0.88)]
best_first = sorted(hits, key=lambda hit: hit[1], reverse=True)
print(best_first[0])     # ('it.pdf', 0.91)
```

`lambda hit: hit[1]` is a small function without a name. It means the same as `def score(hit): return hit[1]`. Use it for such short cases. If it gets longer, write a proper function.

## 6. lambda in practice: sorting, filtering, choosing

A `lambda` is a function that consists of a single expression. It has no name and no `return`, because the value of the expression is returned automatically.

```python
documents = [
    {"name": "hr.pdf", "score": 0.91, "pages": 12},
    {"name": "it.pdf", "score": 0.91, "pages": 3},
    {"name": "faq.pdf", "score": 0.75, "pages": 1},
]

# sort by two values: the best score first, then the fewest pages
ranked = sorted(documents, key=lambda d: (-d["score"], d["pages"]))
print([d["name"] for d in ranked])                 # ['it.pdf', 'hr.pdf', 'faq.pdf']

# the largest one by a certain value
longest = max(documents, key=lambda d: d["pages"])
print(longest["name"])                             # hr.pdf
```

The trick with two values: `key` returns a tuple, and Python compares tuples element by element. The minus sign turns the order around for the score, so that the highest comes first.

There are also `map` and `filter`, which apply a function to every element. You'll see them in older code. A comprehension usually says the same thing more clearly:

```python
texts = [" RAG ", "", " LoRA"]
print(list(filter(None, map(str.strip, texts))))      # ['RAG', 'LoRA']
print([t.strip() for t in texts if t.strip()])        # ['RAG', 'LoRA']
```

## 7. The trap with lambdas in a loop

```python
buttons = []
for name in ["search", "delete", "send"]:
    buttons.append(lambda: f"running {name}")

print([b() for b in buttons])
# ['running send', 'running send', 'running send']
```

Why always `send`? The lambda doesn't remember the **value**, but the **name** `name`. It looks up the value only when it's called, and by then the loop has finished and `name` is `"send"`.

The solution is a default value, because defaults are fixed when the function is created:

```python
buttons = []
for name in ["search", "delete", "send"]:
    buttons.append(lambda name=name: f"running {name}")

print([b() for b in buttons])
# ['running search', 'running delete', 'running send']
```

This is asked in interviews under the name **late binding**. In practice, it happens when you create the tools for an agent in a loop and all of them suddenly do the same thing.

```text
Without the default value                 With name=name

button 1 ---+                             button 1 ---> "search"
button 2 ---+---> name ---> "send"        button 2 ---> "delete"
button 3 ---+     looked up when called   button 3 ---> "send"
                                          fixed when created
```

**How to read this diagram**

Three buttons are created in a loop, and each should do its own action: search, delete, send. On the left is the mistake, and on the right the solution.

1. **On the left,** the three lambdas haven't stored the value, only the name of the variable, `name`. They look it up when somebody presses the button. By then, the loop is finished, and `name` is "send". So all three do the same thing.
2. **On the right,** each lambda has a parameter with a default value: `lambda name=name: ...`. A default value is fixed at the moment when the function is created. So each button gets its own value in its own round.

You meet this whenever functions are created in a loop, for example for the tools of an agent. If all the tools suddenly do what the last one does, this is the reason.

## 8. How an agent calls its tools

Now you have everything you need for the core of an agent:

```python
def get_weather(city: str) -> str:
    """Return the current weather for a city."""
    return f"28 degrees in {city}"

def count_words(text: str) -> int:
    """Count the words in a text."""
    return len(text.split())

TOOLS = {"get_weather": get_weather, "count_words": count_words}

# this is what a model answers when it wants to use a tool
model_wants = {"tool": "count_words", "arguments": {"text": "RAG looks things up"}}

tool = TOOLS[model_wants["tool"]]
print(tool(**model_wants["arguments"]))     # 4
```

```mermaid
sequenceDiagram
    participant M as Model
    participant C as Your code
    participant T as Tool function
    C->>M: question + list of tools with descriptions
    M-->>C: "call count_words with text = ..."
    C->>C: look up the name in TOOLS
    C->>T: tool(**arguments)
    T-->>C: 4
    C->>M: here is the result
    M-->>C: final answer
```

**How to read this diagram**

Time runs from top to bottom. There are three participants: the model, your code in the middle, and the tool function on the right.

1. **Your code asks the model** and sends along a list of the tools that exist.
2. **The model answers** "call `count_words` with text = ...". This is only a text. Nothing has been run yet.
3. **Your code looks up the name** in the dict `TOOLS`. The values in this dict are functions.
4. **Your code calls the function,** `tool(**arguments)`, and gets the 4.
5. **Your code sends the result to the model,** and the model writes the final answer with it.

Notice that there's no arrow from the model to the tool. The model never runs anything itself. It only says **what it would like**. Your code decides whether that happens. If the name isn't in `TOOLS`, nothing is run. This is an essential part of the security of an agent.

And now it's clear why names, docstrings and type hints matter so much. Frameworks turn them into the description that the model uses to choose the right tool.

## How an AI Engineer uses this

The short version above trusts the model too much. A model can invent a tool or forget an argument. In a real agent, the call looks more like this:

```python
def run_tool(tools: dict, wanted: dict) -> str:
    """Run the tool that the model asked for. Never crash, always return text."""
    name = wanted.get("tool")
    function = tools.get(name)
    if function is None:
        return f"Error: there's no tool called {name!r}. Available: {', '.join(tools)}"
    try:
        return str(function(**wanted.get("arguments", {})))
    except TypeError as error:
        return f"Error: wrong arguments for {name}: {error}"

print(run_tool(TOOLS, {"tool": "get_weather", "arguments": {"city": "Delhi"}}))
# 28 degrees in Delhi
print(run_tool(TOOLS, {"tool": "delete_all"}))
# Error: there's no tool called 'delete_all'. Available: get_weather, count_words
```

The error is returned as text instead of stopping the program. The text goes back to the model, which can then correct itself and choose another tool. The dict `tools` is at the same time a list of permissions: what isn't in it can't be called.

## Common mistakes

- Assigning to a global name inside a function and wondering about the `UnboundLocalError`.
- Using `global` to pass results out of a function. Use `return`.
- Writing `TOOLS = {"search": search()}` with brackets. This stores the result, not the function.
- Creating lambdas in a loop without `name=name`.
- Giving a lambda a name: `double = lambda x: x * 2`. If it needs a name, use `def`.
- Calling a function that a model has named without checking whether it's allowed.

## Interview questions with answers

**Question 1: What does LEGB stand for?**

**Answer:** It's the order in which Python looks for a name: local in the function, enclosing in the function around it, global in the file, and built-in. The first match wins.

**Why it matters:** It explains why a variable called `list` or `sum` breaks the built-in function: Python finds yours first.

**Real example:** Somebody names a variable `input = "What is RAG?"`. Twenty lines later, `input("Next question: ")` fails with `'str' object is not callable`.

**Follow-up:** Does an `if` or a `for` create its own scope? **Answer:** No, only functions, classes, modules and comprehensions do. A variable created in a loop still exists after the loop.

---

**Question 2: What does it mean that functions are first-class objects?**

**Answer:** They're values like any other. You can store them in variables and dicts, pass them as arguments and return them from other functions.

**Why it matters:** Decorators, callbacks, sort keys and the tools of an agent are all built on this.

**Real example:** The tool registry of an agent is a dict from names to functions. A new tool is a new entry, and the code of the agent doesn't change.

**Follow-up:** What's the difference between `f` and `f()`? **Answer:** `f` is the function itself, `f()` calls it and gives you the result.

---

**Question 3: When do you use a lambda, and when a normal function?**

**Answer:** A lambda for one short expression that's used in exactly one place, usually as a `key` for sorting. A normal function as soon as it needs a name, a docstring, a test or more than one expression.

**Why it matters:** In a traceback, a lambda is only called `<lambda>`, which makes searching for errors harder.

**Real example:** `sorted(hits, key=lambda h: h["score"])` is fine. A scoring rule with three conditions gets a name and a test.

**Follow-up:** What's late binding? **Answer:** A function looks up names from outside when it's called and not when it's created. That's why all lambdas from a loop see the last value.

## Quick revision

| Idea | Remember |
|---|---|
| LEGB | Local, Enclosing, Global, Built-in |
| `UnboundLocalError` | You assign to the name somewhere in the function, so it's local everywhere in it |
| Closure | An inner function that remembers the variables around it |
| `lambda x: x + 1` | A small function without a name, for one expression |
| `TOOLS["search"](**args)` | Look up a function by name and call it |

## Quick self-check

1. A model wants to call the tool `delete_all`, which isn't in `TOOLS`. What happens with `TOOLS[name]`, and what would be better?
2. What does `sorted(["bb", "a", "ccc"], key=len, reverse=True)` give?
3. Why does `count += 1` fail inside a function if `count` is defined at the top of the file?
4. How do you make a lambda in a loop remember the current value?

<details>
<summary>Answers</summary>

1. You get a `KeyError`, and the program stops. It's better to check with `TOOLS.get(name)` and tell the model that this tool doesn't exist, so that it can choose another one.
2. `['ccc', 'bb', 'a']`. `len` is passed without brackets.
3. The assignment makes `count` local in the whole function, and it has no value yet when it's read.
4. With a default value: `lambda name=name: ...`

</details>

## Resources

- [Python scopes and namespaces](https://docs.python.org/3/tutorial/classes.html#python-scopes-and-namespaces): the official explanation of where names are valid
- [Lambda expressions](https://docs.python.org/3/tutorial/controlflow.html#lambda-expressions): short and official
- [Why do lambdas defined in a loop all return the same result?](https://docs.python.org/3/faq/programming.html#why-do-lambdas-defined-in-a-loop-with-different-values-all-return-the-same-result): the trap from above in the official FAQ

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Functions and modules.

**Previous:** [6: Functions and arguments](06_functions_and_arguments.md) · **Next:** [8: Modules and packages](08_modules_and_packages.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_02_functions_and_modules/07_scope_and_lambda.md)*
