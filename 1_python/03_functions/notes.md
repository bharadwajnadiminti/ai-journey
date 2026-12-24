# Lesson 3: Functions and modules

**Exercises:** `ex1.py`, `ex2.py`, `ex3.py`, `llm_utils.py` with `ex4_main.py`, `bonus.py` in this folder.

**How to study this one:** two sittings.
- Sitting 1: Parts A to C (functions, arguments, scope), then `ex1.py` to `ex3.py`.
- Sitting 2: Part D (functions as values), Part E (modules), the worked example, then `ex4_main.py` and `bonus.py`.

---

## The big picture

So far, each program was one long text. This works for 30 lines. With 3,000 lines, nobody finds anything any more, and the same code appears in five places. **Functions** break a program into small parts with a name. **Modules** distribute these parts over several files.

```mermaid
flowchart LR
    M["main.py<br/>connects everything"] --> P["prompts.py<br/>build_prompt()"]
    M --> R["retrieval.py<br/>search()"]
    M --> C["llm_client.py<br/>ask_model()"]
    M --> E["evals.py<br/>score()"]
```

This is roughly what a real RAG project looks like. Each file has one topic, and each function has one job. If the search gives bad results, you know at once where to look.

---

# Part A: Functions

## A1. Writing code once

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

## A2. What happens during a call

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

Your program waits while the function works. After that, it continues exactly where it stopped, and the call is replaced by the result.

## A3. return isn't print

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

## A4. return ends the function immediately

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

## A5. Refusing bad input

```python
def build_prompt(role, question):
    question = question.strip()
    if not question:
        raise ValueError("question must not be empty")
    return f"You are a {role}.\n\nQuestion: {question}"

print(build_prompt("SQL expert", " What is a CTE? "))
```

`raise` stops the function with an error. That may sound harsh, but the alternative is worse: an empty question would be sent to the model, cost money, and return a strange answer, and nobody would know why. **Fail early and with a clear message.** Lesson 4 shows how the caller can react to it.

---

# Part B: Arguments

## B1. By position or by name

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

## B2. *args and **kwargs: any number of arguments

```python
def show(*args, **kwargs):
    print(args)
    print(kwargs)

show(1, 2, model="small", stream=True)
# (1, 2)
# {'model': 'small', 'stream': True}
```

`*args` collects all the arguments without a name in a tuple. `**kwargs` collects all those with a name in a dict. The names are only a convention; what counts are the stars. You need this when a function passes on arguments that it doesn't know itself. In Lesson 6, every decorator will use it.

The stars also work in the **other direction**, when calling:

```python
settings = {"model": "large", "temperature": 0.0}
print(ask("Hi", **settings))      # large (0.0): Hi
```

The dict is unpacked, and each key becomes a named argument. This happens all the time: settings come from a file as a dict and go straight into the call.

It's also exactly how an **agent** calls a tool. The model answers with a name and a dict of arguments, and your code writes `tool(**arguments)`.

## B3. The trap with lists as a default value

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

## B4. What happens to a list that you pass in?

```python
def add_system_message(messages):
    messages.insert(0, {"role": "system", "content": "Be brief."})

chat = [{"role": "user", "content": "Hi"}]
add_system_message(chat)
print(len(chat))       # 2    your list was changed!
```

The function doesn't get a copy but the same list (you know this from Lesson 1, Part F). If it changes the list, you see it outside as well. It's often safer to return a new list:

```python
def with_system_message(messages):
    return [{"role": "system", "content": "Be brief."}] + messages

chat = [{"role": "user", "content": "Hi"}]
longer = with_system_message(chat)
print(len(chat), len(longer))     # 1 2
```

---

# Part C: Where a name is valid

## C1. Local and global

```python
def calculate():
    secret = 42
    return secret

print(calculate())     # 42
# print(secret)        -> NameError: name 'secret' is not defined
```

Variables in a function exist only there and only during the call. This is an advantage. You can use the name `text` in ten functions without them getting in each other's way. What the function needs goes in through the parameters, and what it produces comes out through `return`.

## C2. Where Python looks for a name

If a function uses a name, Python searches in four places, in this order. The first letters make up the word **LEGB**:

```mermaid
flowchart LR
    L["Local<br/>in this function"] --> E["Enclosing<br/>in the function around it"] --> G["Global<br/>at the top level of the file"] --> B["Built-in<br/>len, print, sum"] --> X["not found: NameError"]
```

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

## C3. The error that confuses everybody once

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

---

# Part D: Functions are values

## D1. Passing a function to another one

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

## D2. How an agent calls its tools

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

The important point: the model never runs anything itself. It only says **what it would like**. Your code decides whether that happens. If the name isn't in `TOOLS`, nothing is run. This is an essential part of the security of an agent.

And now it's clear why names, docstrings and type hints matter so much. Frameworks turn them into the description that the model uses to choose the right tool.

## D3. A first look at type hints

```python
def cut(text: str, size: int = 500) -> list[str]:
    """Cut a text into pieces of `size` characters."""
    pieces = []
    for start in range(0, len(text), size):
        pieces.append(text[start:start + size])
    return pieces

print(cut("abcdefg", 3))      # ['abc', 'def', 'g']
```

`text: str` says "text should be a string", and `-> list[str]` says "a list of strings comes back". Python doesn't check it, but your editor warns you, and libraries such as FastAPI and Pydantic work with it. More in Lesson 6.

---

# Part E: Modules

## E1. A module is a file

Every `.py` file is a module that others can import. Create this file:

```python
"""Small helpers for text."""

MAX_LENGTH = 100


def shorten(text: str, length: int = MAX_LENGTH) -> str:
    """Cut the text if it's too long and add three dots."""
    if len(text) <= length:
        return text
    return text[:length - 3] + "..."


if __name__ == "__main__":
    print(shorten("a long sentence for testing", 10))
```

And in a second file next to it:

```python
import text_tools
from text_tools import shorten

print(shorten("What is retrieval augmented generation?", 15))    # What is retr...
print(text_tools.MAX_LENGTH)                                     # 100
```

`import text_tools` fetches the whole module, and you write its name in front. `from text_tools import shorten` fetches only one function. Avoid `from text_tools import *`, because then nobody can see where a name comes from.

## E2. What does `if __name__ == "__main__"` mean?

When you import a file, Python runs it **once from top to bottom**. If there were a loose `print` or even an API call in it, that would happen with every import.

Python sets the variable `__name__` for this. If you start the file directly, it contains `"__main__"`. If it's imported, it contains the name of the module.

```mermaid
flowchart TD
    S["text_tools.py is run"] --> Q{"How was it started?"}
    Q -->|"python text_tools.py"| A["__name__ is '__main__'<br/>the test at the bottom runs"]
    Q -->|"import text_tools"| B["__name__ is 'text_tools'<br/>only the functions are created"]
```

So the block at the bottom is the place for "only when started directly".

## E3. Packages: folders of modules

```text
my_app/
├── __init__.py       marks the folder as a package, may be empty
├── prompts.py
└── llm_client.py
main.py
```

In `main.py`, you then write `from my_app.prompts import build_prompt`. The dot stands for the folder.

There are three sources for modules: your own files, the **standard library**, which comes with Python (`math`, `json`, `datetime`), and libraries that you install with `pip install` into your `.venv`.

## E4. When the import doesn't work

| Error message | Most common cause |
|---|---|
| `No module named 'text_tools'` | You're starting the program from a different folder, or there's a typo |
| `No module named 'httpx'` | Not installed, or `.venv` isn't switched on |
| `cannot import name 'x' from 'y'` | The function has a different name, or two files import each other |
| `module 'random' has no attribute 'choice'` | Your own file is called `random.py` and hides the original |

The third case is called a **circular import**: `a.py` imports `b.py`, and `b.py` imports `a.py`. Neither can be loaded completely. The solution is to move what both of them need to a third file.

---

# Worked example: a small prompt toolbox

```python
"""Helpers for building prompts and checking their size."""
import math

CHARS_PER_TOKEN = 4


def estimate_tokens(text: str) -> int:
    """Estimate the number of tokens, rounded up."""
    return math.ceil(len(text) / CHARS_PER_TOKEN)


def build_prompt(role: str, question: str, rules: list[str] | None = None) -> str:
    """Build a prompt from a role, optional rules and a question."""
    question = question.strip()
    if not question:
        raise ValueError("question must not be empty")

    lines = [f"You are a {role.strip()}."]
    if rules:
        lines.append("Rules:")
        for rule in rules:
            lines.append(f"- {rule}")
    lines.append("")
    lines.append(f"Question: {question}")
    return "\n".join(lines)


def fits(text: str, limit: int) -> bool:
    """Say whether the text stays within the token limit."""
    return estimate_tokens(text) <= limit


if __name__ == "__main__":
    example = build_prompt("SQL expert", "What is a CTE?", ["Answer in 3 points"])
    print(example)
    print(estimate_tokens(example), "tokens")
```

And the program that uses it:

```python
from prompt_tools import build_prompt, fits

prompt = build_prompt("data analyst", " How do window functions work? ", ["Give one example"])
print(prompt)
print("ready to send" if fits(prompt, 100) else "too long")
```
```text
You are a data analyst.
Rules:
- Give one example

Question: How do window functions work?
ready to send
```

What to take from it:

- Every function does **one** thing, and its name says what.
- None of them prints anything. The program decides that.
- `rules` has `None` as its default and not `[]`.
- An empty question is refused at once.
- The caller doesn't need to know **how** tokens are estimated. If you later replace the estimate with a proper count, only one line changes in one file.

---

## Common beginner mistakes

- `print` instead of `return`.
- Forgetting the brackets: `estimate_tokens` is the function, `estimate_tokens()` is the call.
- A list or dict as a default value.
- Functions that do three things. You recognise them by the "and" in the description.
- Changing a list that was passed in without mentioning it.
- Giving a file the same name as a standard module, such as `json.py`.
- Code at the top level of a module that runs with every import.

## Checklist for a good function

- [ ] Does one job, and the name says which (`estimate_tokens`, not `process`)
- [ ] Returns a value and doesn't print
- [ ] Type hints for the parameters and the result
- [ ] A docstring of one line
- [ ] No list or dict as a default value
- [ ] Special cases considered: empty text, empty list, zero
- [ ] Short enough to read without scrolling

---

## Interview questions with full answers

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

---

## Quick self-check

1. What does a function without `return` give back?
2. Why is `def f(items=[])` a bug?
3. When does the code under `if __name__ == "__main__":` run?
4. `def total(xs): print(sum(xs))`. How do you change it so that `total([1, 2]) + 1` works?
5. In `ask("Hi", temperature=0.9)`, which argument is passed by position and which by name?
6. A model wants to call the tool `delete_all`, which isn't in `TOOLS`. What happens with `TOOLS[name]`, and what would be better?

<details>
<summary>Answers</summary>

1. `None`.
2. The list is created only once and shared by all calls.
3. Only when the file is started directly, not when it's imported.
4. `return sum(xs)` instead of `print(sum(xs))`.
5. `"Hi"` by position, `temperature=0.9` by name.
6. You get a `KeyError`, and the program stops. It's better to check with `TOOLS.get(name)` and tell the model that this tool doesn't exist, so that it can choose another one.

</details>

**Previous:** [Lesson 2](../02_control_flow/notes.md) · **Next:** [Lesson 4: comprehensions, exceptions, files and JSON](../04_comprehensions_errors_files/notes.md)
