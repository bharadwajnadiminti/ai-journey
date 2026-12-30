# 6: Functions and arguments

**[Topic 2: Functions and modules](../README.md#topic-2-functions-and-modules)** · **Sub-topic 6 of 19** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [5: Dicts, tuples and sets](../topic_01_fundamentals/05_dicts_tuples_sets.md) · **Next:** [7: Scope, lambda and functions as values](07_scope_and_lambda.md)

---

## Overview

A function is a piece of code with a name. You write it once and use it as often as you like. This sub-topic shows how to write functions that others can understand, how arguments work, and which trap has caused a data leak in more than one chatbot.

**After this sub-topic you can**

- write functions with `return`, default values and a docstring
- explain the difference between `print` and `return`
- use `*args` and `**kwargs`
- avoid the trap with a list as a default value

**Why an AI Engineer needs it:** an agent's tools are functions. The model reads the name, the docstring and the arguments of your function to decide when to call it. So a badly named function isn't only ugly, it leads to wrong answers.

## The big picture

So far, each program was one long text. This works for 30 lines. With 3,000 lines, nobody finds anything any more, and the same code appears in five places. **Functions** break a program into small parts with a name. **Modules** distribute these parts over several files.

```mermaid
flowchart LR
    M["main.py<br/>connects everything"] --> P["prompts.py<br/>build_prompt()"]
    M --> R["retrieval.py<br/>search()"]
    M --> C["llm_client.py<br/>ask_model()"]
    M --> E["evals.py<br/>score()"]
```

**How to read this diagram**

This is roughly what a real RAG project looks like. On the left is `main.py`, which connects everything. On the right are four files with one function each.

1. **`prompts.py`:** `build_prompt()` puts together the text for the model.
2. **`retrieval.py`:** `search()` finds the passages that fit the question.
3. **`llm_client.py`:** `ask_model()` sends the prompt and returns the answer.
4. **`evals.py`:** `score()` measures how good the answer is.

Each file has one topic, and each function has one job. If the search gives bad results, you know at once where to look. And if you change the model provider, you change `ask_model()` and nothing else. The arrows only go from `main.py` to the others. The four don't need to know anything about each other.

## 1. Writing code once

You need the estimated number of tokens in several places. Without a function, you'd write the same calculation each time. If you later find a mistake in it, you'd have to correct it everywhere, and you'd surely forget one place.

```python
import math

def estimate_tokens(text, chars_per_token=4):
    """Estimate the number of tokens, rounded up."""
    return math.ceil(len(text) / chars_per_token)

print(estimate_tokens("What is RAG?"))         # 3
print(estimate_tokens("Explain embeddings"))   # 5
```

The parts:

- `def` starts the definition, followed by the name.
- `text` and `chars_per_token` are the **parameters**: names for what the function receives.
- The text in three quotes is the **docstring**. It says in one sentence what the function does. Editors show it, and so do AI frameworks, as you'll see.
- `return` gives back the result.

The definition alone does nothing yet. Only the **call**, `estimate_tokens("...")`, runs the code.

## 2. What happens during a call

```mermaid
sequenceDiagram
    participant M as Your program
    participant F as estimate_tokens
    M->>F: call with text = "What is RAG?"
    Note over F: a fresh private area is created<br/>text = "What is RAG?"<br/>chars_per_token = 4
    F->>F: calculates 12 / 4, rounded up
    F-->>M: return 3
    Note over F: the private area is thrown away
    M->>M: goes on with the value 3
```

**How to read this diagram**

Time runs from top to bottom. On the left is your program, and on the right is the function `estimate_tokens`.

1. **The call:** your program passes in the text "What is RAG?".
2. **A fresh private area is created.** In it are the two parameters: `text` with your value, and `chars_per_token` with the default value 4, because you didn't pass anything for it.
3. **The function calculates:** the text has 12 characters, 12 divided by 4 is 3.
4. **`return 3`:** the dotted arrow carries the result back.
5. **The private area is thrown away.** That's why you can't use `text` or other variables of the function outside it.
6. **Your program goes on with the 3.** The call is replaced by the result.

Your program waits while the function works. After that, it continues exactly where it stopped.

## 3. return isn't print

This is the misunderstanding that costs beginners the most time:

```python
def with_print(x):
    print(x * 2)

def with_return(x):
    return x * 2

a = with_print(5)      # 10       is shown on the screen
b = with_return(5)     # shows nothing
print(a)               # None
print(b + 1)           # 11
```

`print` shows something to a **person**. `return` gives something to the **program**, which can go on working with it. A function without `return` gives back `None`.

The rule: functions calculate and return. Only the outermost part of the program prints. Such a function can be used in a script, on a website, and in a test.

```mermaid
flowchart LR
    F["function calculates 42"] -->|"print(42)"| S["screen<br/>a person can read it,<br/>the program can't use it"]
    F -->|"return 42"| V["back to the caller<br/>result = f() holds 42<br/>and can be used further"]
```

**How to read this diagram**

The function has calculated 42. The two arrows show what can happen to it.

1. **`print(42)`, upper way:** the number appears on the screen. You can read it, but it's lost for the program. `result = f()` then contains `None`.
2. **`return 42`, lower way:** the number goes back to the caller. `result` holds 42, and you can calculate with it, save it or pass it on.

In the exercises, you often don't notice the difference, because in both cases you see a 42. You notice it as soon as another function needs the result: `f() + 1` fails with a `TypeError`, because `None + 1` isn't possible.

**Remember:** `print` is for people, `return` is for the program.

## 4. return ends the function immediately

```python
def choose_model(tokens, is_urgent=False):
    if tokens > 8000:
        return "large-context"
    if is_urgent:
        return "fast"
    return "cheap"

print(choose_model(9000))                    # large-context
print(choose_model(100, is_urgent=True))     # fast
print(choose_model(100))                     # cheap
```

After a `return`, nothing else in the function is run. That's why you don't need an `elif` here. Handling special cases first and then leaving is called **early return**. It keeps the code flat instead of nesting it deeper and deeper.

A function can also return several values. It's actually a tuple that you unpack straight away:

```python
def lowest_and_highest(scores):
    return min(scores), max(scores)

low, high = lowest_and_highest([0.7, 0.9, 0.6])
print(low, high)      # 0.6 0.9
```

## 5. Refusing bad input

```python
def build_prompt(role, question):
    question = question.strip()
    if not question:
        raise ValueError("question must not be empty")
    return f"You are a {role}.\n\nQuestion: {question}"

print(build_prompt("SQL expert", " What is a CTE? "))
```

`raise` stops the function with an error. That may sound harsh, but the alternative is worse: an empty question would be sent to the model, cost money, and return a strange answer, and nobody would know why. **Fail early and with a clear message.** [10: Exceptions](../topic_03_data_and_errors/10_exceptions.md) shows how the caller can react to it.

## 6. By position or by name

```python
def ask(prompt, model="small", temperature=0.2):
    return f"{model} ({temperature}): {prompt}"

print(ask("Hi"))                          # small (0.2): Hi
print(ask("Hi", "large"))                 # large (0.2): Hi
print(ask("Hi", temperature=0.9))         # small (0.9): Hi
print(ask(model="large", prompt="Hi"))    # large (0.2): Hi
```

`model` and `temperature` have **default values**, so you may leave them out. If you pass a value by name, the order doesn't matter, and the reader sees at once what it means. For yes/no values and numbers, always use the name: `search("leave", 5, True)` says nothing, `search("leave", top_k=5, rerank=True)` says everything.

You can even **force** callers to use the name. Everything after a `*` on its own has to be named:

```python
def search(query, *, top_k=5):
    return f"{query}: best {top_k}"

print(search("leave policy", top_k=3))    # leave policy: best 3
# search("leave policy", 3)  -> TypeError
```

## 7. *args and **kwargs: any number of arguments

```python
def show(*args, **kwargs):
    print(args)
    print(kwargs)

show(1, 2, model="small", stream=True)
# (1, 2)
# {'model': 'small', 'stream': True}
```

`*args` collects all the arguments without a name in a tuple. `**kwargs` collects all those with a name in a dict. The names are only a convention; what counts are the stars. You need this when a function passes on arguments that it doesn't know itself. In [Decorators](../../03_professional_python/topic_01_advanced_python/02_decorators.md), every decorator will use it.

The stars also work in the **other direction**, when calling:

```python
settings = {"model": "large", "temperature": 0.0}
print(ask("Hi", **settings))      # large (0.0): Hi
```

The dict is unpacked, and each key becomes a named argument. This happens all the time: settings come from a file as a dict and go straight into the call.

It's also exactly how an **agent** calls a tool. The model answers with a name and a dict of arguments, and your code writes `tool(**arguments)`.

```text
show( 1, 2,          model="small", stream=True )
      |  |                 |            |
      +--+                 +-----+------+
        |                        |
        v                        v
args = (1, 2)            kwargs = {"model": "small", "stream": True}
without a name: tuple    with a name: dict
```

**How to read this diagram**

The upper line is the call. The brackets below it show how Python sorts the arguments.

1. **Arguments without a name,** here `1` and `2`, go to the left. Python packs them into a tuple called `args`, in the order in which you wrote them.
2. **Arguments with a name,** here `model="small"` and `stream=True`, go to the right. Python packs them into a dict called `kwargs`. The name becomes the key.

Inside the function, you use them like a normal tuple and a normal dict, for example `args[0]` or `kwargs["model"]`.

You'll see this often in wrappers around a model call. The wrapper doesn't need to know all the settings. It accepts `**kwargs` and passes them on unchanged with `client.generate(prompt, **kwargs)`.

## 8. The trap with lists as a default value

A favourite question in interviews:

```python
def add_message(text, history=[]):
    history.append(text)
    return history

print(add_message("Hi from Asha"))     # ['Hi from Asha']
print(add_message("Hi from Ravi"))     # ['Hi from Asha', 'Hi from Ravi']  !
```

Why does Ravi see Asha's message? The default value is created **only once**, when Python reads the `def` line, and not for each call. All calls share the same list.

```mermaid
flowchart LR
    D["def add_message(...)<br/>creates ONE list"] --> L["the list"]
    C1["call 1"] --> L
    C2["call 2"] --> L
```

**How to read this diagram**

Three boxes on the left, and all the arrows lead to the same list on the right. That's the whole problem.

1. **The `def` line runs only once,** when Python reads the file. At that moment, the default value `[]` is created, one single list.
2. **Call 1** uses the default value and adds a message to this list.
3. **Call 2** also uses the default value. It gets the same list, and the message from call 1 is still in it.

You'd expect a new empty list with each call. But the default value belongs to the function and not to the call.

The solution is always the same: `None` as the default, and create a new list inside.

The solution is always the same: `None` as the default, and create a new list inside.

```python
def add_message(text, history=None):
    if history is None:
        history = []
    history.append(text)
    return history

print(add_message("Hi from Asha"))     # ['Hi from Asha']
print(add_message("Hi from Ravi"))     # ['Hi from Ravi']
```

In a chatbot, this bug would mean that users see each other's messages. That's not a small flaw but a data leak.

## 9. What happens to a list that you pass in?

```python
def add_system_message(messages):
    messages.insert(0, {"role": "system", "content": "Be brief."})

chat = [{"role": "user", "content": "Hi"}]
add_system_message(chat)
print(len(chat))       # 2    your list was changed!
```

The function doesn't get a copy but the same list (you know this from [03: Lists and copies](../topic_01_fundamentals/03_lists_and_copies.md)). If it changes the list, you see it outside as well. It's often safer to return a new list:

```python
def with_system_message(messages):
    return [{"role": "system", "content": "Be brief."}] + messages

chat = [{"role": "user", "content": "Hi"}]
longer = with_system_message(chat)
print(len(chat), len(longer))     # 1 2
```

```text
messages.insert(0, ...)       changes the one list that both names point to

    chat     ---+
                +--->  [system, "Hi"]
    messages ---+

return [system] + messages    builds a second list, the first one stays as it was

    chat     ------->  ["Hi"]
    longer   ------->  [system, "Hi"]
```

**How to read this diagram**

There are two cases. In both, you've passed your list `chat` to a function, and inside it's called `messages`.

1. **Upper case, `messages.insert(0, ...)`:** both names point to one list. The function puts the system message into it, and your `chat` outside has changed as well. If you call the function twice, there are two system messages in it.
2. **Lower case, `return [system] + messages`:** the plus sign builds a second list. Your `chat` still contains only "Hi", and the longer version comes back as the result.

The lower version is nearly always better. Whoever calls it doesn't get a surprise, because nothing changes that they didn't change themselves.

**Remember:** passing a list doesn't make a copy. Methods such as `append`, `insert` and `sort` change the original.

## 10. A first look at type hints

```python
def cut(text: str, size: int = 500) -> list[str]:
    """Cut a text into pieces of `size` characters."""
    pieces = []
    for start in range(0, len(text), size):
        pieces.append(text[start:start + size])
    return pieces

print(cut("abcdefg", 3))      # ['abc', 'def', 'g']
```

`text: str` says "text should be a string", and `-> list[str]` says "a list of strings comes back". Python doesn't check it, but your editor warns you, and libraries such as FastAPI and Pydantic work with it. More in [Type hints](../../03_professional_python/topic_01_advanced_python/04_type_hints.md).

## Checklist for a good function

- [ ] Does one job, and the name says which (`estimate_tokens`, not `process`)
- [ ] Returns a value and doesn't print
- [ ] Type hints for the parameters and the result
- [ ] A docstring of one line
- [ ] No list or dict as a default value
- [ ] Special cases considered: empty text, empty list, zero
- [ ] Short enough to read without scrolling

## How an AI Engineer uses this

The code that calls a model is written once, as a function, and the rest of the application uses only this function. That's how it starts in most projects:

```python
def build_messages(question: str, history: list[dict] | None = None,
                   system: str = "You are a helpful assistant.") -> list[dict]:
    """Build the message list for a chat model.

    The history is never changed. Raises ValueError for an empty question.
    """
    if not question.strip():
        raise ValueError("question must not be empty")
    messages = [{"role": "system", "content": system}]
    messages += history or []
    messages.append({"role": "user", "content": question.strip()})
    return messages

old = [{"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Hello!"}]
print(len(build_messages("What is RAG?", old)))      # 4
print(len(old))                                       # 2
```

Three things from this sub-topic are in it. The default for `history` is `None` and not a list. An empty question is refused before it costs money. And the function returns something new instead of changing the caller's list.

## Common mistakes

- `print` instead of `return`.
- Forgetting the brackets: `estimate_tokens` is the function, `estimate_tokens()` is the call.
- A list or dict as a default value.
- Functions that do three things. You recognise them by the "and" in the description.
- Changing a list that was passed in without mentioning it.
- Different kinds of return values, sometimes a list and sometimes `False`. The caller then has to check each time. Return an empty list, or raise an error.

## Interview questions with answers

**Question 1: Explain the problem with mutable default arguments.**

**Answer:** Default values are created once, when the function is defined. If the default is a list and the function changes it, the change remains for the next call. The solution is `None` as the default, and a new list inside the function.

**Real example:** `def chat(message, history=[])` in a web application. All users for whom no history is passed share one list, and they see each other's messages.

**Follow-up:** Can it ever be useful? **Answer:** Some people use it as a simple cache. But `functools.lru_cache` is clearer for this.

---

**Question 2: Does Python pass arguments by value or by reference?**

**Answer:** Neither of the two exactly. The function receives a reference to the same object, which is called "call by object reference" or "call by sharing". If the function **changes** the object, for example with `append`, the caller sees it. If it **assigns** a new value to the parameter, the caller doesn't notice.

```python
def change(items):
    items.append(1)      # visible outside
    items = [99]         # not visible outside

data = []
change(data)
print(data)              # [1]
```

**Follow-up:** How do you prevent unwanted changes? **Answer:** Return a new object, pass a copy, or use immutable types such as tuples.

---

**Question 3: What are `*args` and `**kwargs`, and where have you used them?**

**Answer:** They collect any number of positional arguments in a tuple and named arguments in a dict. I use them in wrappers that pass on everything, such as decorators. When calling, `**` unpacks a dict into named arguments.

**Real example:** calling an agent's tool: `TOOLS[name](**arguments)`.

**Follow-up:** What's the danger? **Answer:** If the function accepts everything, typing mistakes aren't noticed. With arguments from a model, I check them first, for example with Pydantic, because the model can invent names or leave some out.

---

**Question 4: What's a pure function, and why is it useful?**

**Answer:** Its result depends only on its inputs, and it changes nothing outside. The same input always gives the same output.

**Why it matters:** it's easy to test, can be cached safely, and can run in parallel. `estimate_tokens` is pure. A function that calls a model isn't.

**Follow-up:** How do you structure a program around this? **Answer:** As much logic as possible in pure functions, such as building prompts and checking answers, and the calls to the outside in a thin layer around it.

---

**Short ones**

| Question | Answer |
|---|---|
| Parameter or argument? | The name in the definition, and the value in the call |
| What does LEGB mean? | The order in which names are searched: local, enclosing, global, built-in |
| What does `if __name__ == "__main__"` do? | The block runs only when the file is started directly |
| Module or package? | A file, or a folder of files |
| What's a lambda? | A small function without a name, with one expression |

## Quick revision

| Idea | Remember |
|---|---|
| `return` | Gives the result back and ends the function |
| `print` | Only shows something on the screen |
| No `return` | The result is `None` |
| `def f(x, size=500)` | `size` has a default, so it can be left out |
| `*args`, `**kwargs` | Any number of unnamed and named arguments |
| Mutable default | Always `None`, and create the list inside |

## Quick self-check

1. What does a function without `return` give back?
2. Why is `def f(items=[])` a bug?
3. `def total(xs): print(sum(xs))`. How do you change it so that `total([1, 2]) + 1` works?
4. In `ask("Hi", temperature=0.9)`, which argument is passed by position and which by name?

<details>
<summary>Answers</summary>

1. `None`.
2. The list is created only once and shared by all calls.
3. `return sum(xs)` instead of `print(sum(xs))`.
4. `"Hi"` by position, `temperature=0.9` by name.

</details>

## Resources

- [Defining functions](https://docs.python.org/3/tutorial/controlflow.html#defining-functions): the official tutorial, including default values and `*args`
- [Why are default values shared between objects?](https://docs.python.org/3/faq/programming.html#why-are-default-values-shared-between-objects): the official answer to the most famous trap
- [PEP 257](https://peps.python.org/pep-0257/): how to write docstrings

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Functions and modules.

**Previous:** [5: Dicts, tuples and sets](../topic_01_fundamentals/05_dicts_tuples_sets.md) · **Next:** [7: Scope, lambda and functions as values](07_scope_and_lambda.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_02_functions_and_modules/06_functions_and_arguments.md)*
