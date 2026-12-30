# 8: Modules and packages

**[Topic 2: Functions and modules](../README.md#topic-2-functions-and-modules)** · **Sub-topic 8 of 19** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [7: Scope, lambda and functions as values](07_scope_and_lambda.md) · **Next:** [9: Comprehensions](../topic_03_data_and_errors/09_comprehensions.md)

---

## Overview

As soon as a program has more than about 200 lines, it's split into several files. Each file is a **module**, and a folder of modules is a **package**. This sub-topic shows how files use each other, and what to do when the import doesn't work.

**After this sub-topic you can**

- move functions to their own file and import them
- explain `if __name__ == "__main__"`
- build a small package
- find the cause of the usual import errors

**Why an AI Engineer needs it:** the code for prompts, search and model calls belongs in separate files, so that tests, the web service and a nightly job can all use the same functions.

```mermaid
flowchart TD
    P["prompts.py<br/>build_prompt"] --> A["app.py<br/>the web service"]
    P --> J["nightly_job.py"]
    P --> T["test_prompts.py"]
    L["llm_client.py<br/>generate"] --> A
    L --> J
```

**How to read this diagram**

On the left are two files with functions, and on the right are the three programs that use them. An arrow means "is imported by".

1. **`prompts.py`** with `build_prompt` is used by all three: the web service, the nightly job and the tests.
2. **`llm_client.py`** with `generate` is used by two of them. The tests don't import it, because they shouldn't call a real model.

One function, three users. If you improve the prompt, you change one file, and all three get the new version. If you had copied the function into each of the three programs, you'd have to remember all three places. After a few weeks, one of them would be forgotten, and the nightly job would work with an old prompt.

One function, three users. If you improve the prompt, you change one file, and all three get the new version.

## 1. A module is a file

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

Save it as `text_tools.py`. And in a second file next to it:

```python
import text_tools
from text_tools import shorten

print(shorten("What is retrieval augmented generation?", 15))    # What is retr...
print(text_tools.MAX_LENGTH)                                     # 100
```

`import text_tools` fetches the whole module, and you write its name in front. `from text_tools import shorten` fetches only one function. Avoid `from text_tools import *`, because then nobody can see where a name comes from.

```mermaid
flowchart LR
    T["text_tools.py<br/>shorten(), MAX_LENGTH"] -->|"import text_tools"| A["you write<br/>text_tools.shorten(...)"]
    T -->|"from text_tools import shorten"| B["you write<br/>shorten(...)"]
```

**How to read this diagram**

On the left is the file `text_tools.py` with a function and a constant. The two arrows show the two ways of importing it.

1. **`import text_tools`:** you get the whole module under its name. You then write `text_tools.shorten(...)`. It's a little longer, but every reader sees at once where the function comes from.
2. **`from text_tools import shorten`:** you get only this one function, and you write `shorten(...)`. Shorter, but if you have a function of your own with the same name, one replaces the other without a warning.

In both cases, Python runs the whole file `text_tools.py` once. The second way doesn't load less, it only gives you fewer names.

**A common rule:** use the long form for modules with many functions, and the short one if you need one or two names often.

## 2. What does `if __name__ == "__main__"` mean?

When you import a file, Python runs it **once from top to bottom**. If there were a loose `print` or even an API call in it, that would happen with every import.

Python sets the variable `__name__` for this. If you start the file directly, it contains `"__main__"`. If it's imported, it contains the name of the module.

```mermaid
flowchart TD
    S["text_tools.py is run"] --> Q{"How was it started?"}
    Q -->|"python text_tools.py"| A["__name__ is '__main__'<br/>the test at the bottom runs"]
    Q -->|"import text_tools"| B["__name__ is 'text_tools'<br/>only the functions are created"]
```

**How to read this diagram**

The same file can be used in two ways. Python tells you which one it is through the variable `__name__`.

1. **Left way, `python text_tools.py`:** you start the file directly. Python sets `__name__` to `'__main__'`. The condition at the bottom of the file is true, and the block runs, for example a short test.
2. **Right way, `import text_tools`:** another file wants to use the functions. Now `__name__` is `'text_tools'`. The condition is false, and the block is skipped. Only the functions are created.

So the block at the bottom is the place for "only when started directly".

Without this line, an import would also run your test, and in the worst case it would call a model and cost money.

## 3. Packages: folders of modules

```text
my_app/
├── __init__.py       marks the folder as a package, may be empty
├── prompts.py
└── llm_client.py
main.py
```

In `main.py`, you then write `from my_app.prompts import build_prompt`. The dot stands for the folder.

There are three sources for modules: your own files, the **standard library**, which comes with Python (`math`, `json`, `datetime`), and libraries that you install with `pip install` into your `.venv`.

## 4. When the import doesn't work

| Error message | Most common cause |
|---|---|
| `No module named 'text_tools'` | You're starting the program from a different folder, or there's a typo |
| `No module named 'httpx'` | Not installed, or `.venv` isn't switched on |
| `cannot import name 'x' from 'y'` | The function has a different name, or two files import each other |
| `module 'random' has no attribute 'choice'` | Your own file is called `random.py` and hides the original |

The third case is called a **circular import**: `a.py` imports `b.py`, and `b.py` imports `a.py`. Neither can be loaded completely. The solution is to move what both of them need to a third file.

## 5. Where Python looks for a module

When you write `import text_tools`, Python goes through a list of folders and takes the first match:

1. the folder of the file that you **started**
2. the standard library
3. the libraries installed in your `.venv`

You can look at the list yourself:

```python
import sys
print(type(sys.path).__name__)      # list
print(len(sys.path) > 0)            # True
```

Two typical problems follow from this order. Your own file `json.py` is found before the real `json`, because your folder comes first. And `import text_tools` works when you start a file next to it, but not when you start a file in another folder.

For packages, start the program from the folder **above** the package with `-m`:

```shell
python -m my_app.main
```

`-m` means "run this module". Python then takes the current folder as the starting point, and `from my_app.prompts import build_prompt` works.

```mermaid
flowchart LR
    I["import text_tools"] --> A{"already<br/>imported?"}
    A -->|"yes"| OK["use it"]
    A -->|"no"| B{"in the folder of the<br/>file you started?"}
    B -->|"yes"| OK
    B -->|"no"| C{"in the standard library?<br/>(json, math)"}
    C -->|"yes"| OK
    C -->|"no"| D{"installed<br/>in the .venv?"}
    D -->|"yes"| OK
    D -->|"no"| E["ModuleNotFoundError"]
```

**How to read this diagram**

You write `import text_tools`. Python goes through these questions from left to right and stops at the first yes.

1. **Already imported?** Then it uses the one in memory. That's why a module only runs once, even if ten files import it.
2. **In the folder of the file you started?** That's how it finds your own modules.
3. **In the standard library?** That's where `json` and `math` come from.
4. **Installed in the `.venv`?** That's where libraries such as `httpx` are.
5. **Nowhere?** `ModuleNotFoundError`.

This explains two common problems. If you get the error although you installed the library, the wrong `.venv` is usually active. And if you call your own file `json.py`, Python finds it in step 2 and never gets to the real one in step 3. So don't name your files after modules.

## 6. What belongs in which file?

A good question to ask: **what would make me change this file?** If there are two unrelated answers, make two files out of it.

| File | Contents |
|---|---|
| `prompts.py` | Texts and the functions that build prompts |
| `llm_client.py` | The only file that knows the API of the model |
| `retrieval.py` | Searching for documents |
| `settings.py` | Model names, limits, keys from the environment |
| `main.py` | Puts everything together and starts the program |

Avoid files with the name `utils.py` that collect everything. After half a year, nobody finds anything in them.

The imports are at the top, in three groups with an empty line between them:

```python
import json                                # 1. standard library
import math

import httpx                               # 2. installed libraries

# from my_app.prompts import build_prompt  # 3. your own modules
print(math.ceil(4.2))                      # 5
```

## Worked example: a small prompt toolbox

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

Save this as `prompt_tools.py`. And here's the program that uses it:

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

## How an AI Engineer uses this

The split pays off on the day when you change the model provider. If the call to the API is in only one file, you change that one file. In a project where every file calls the API itself, you change twenty places and forget the twenty-first.

It also makes testing possible. A test imports `build_prompt` and checks the text, without calling a model and without costs. That only works if importing the file doesn't start anything. A file with a loose API call at the bottom would send a request with every test run. That's the practical reason for `if __name__ == "__main__":`.

## Common mistakes

- Giving a file the same name as a standard module, such as `json.py`.
- Code at the top level of a module that runs with every import.
- Starting a file inside a package directly. Start it with `python -m package.module` from the folder above.
- Writing `from module import *`. Nobody can see any more where a name comes from.
- Two files that import each other. Move the shared part to a third file.

## Interview questions with answers

**Question 1: What does `if __name__ == "__main__":` do?**

**Answer:** The code below it only runs if the file is started directly. When it's imported, `__name__` contains the name of the module, so the block is skipped.

**Why it matters:** The same file can be a program and a collection of functions. Tests can import it without starting anything.

**Real example:** `prompts.py` prints an example prompt when it's started directly. The web service imports it, and nothing is printed.

**Follow-up:** What happens if you import the same module twice? **Answer:** The code runs only the first time. After that, Python uses the module that's already in memory, in `sys.modules`.

---

**Question 2: What's the difference between a module, a package and a library?**

**Answer:** A module is one `.py` file. A package is a folder with modules. A library is something that you install, and it consists of one or more packages.

**Why it matters:** Error messages use these words. `No module named 'httpx'` means that Python found neither a file nor a folder with that name.

**Real example:** `httpx` is the library that you install, `httpx` is also the package that you import. They're not always the same: you install `python-dotenv` and import `dotenv`.

**Follow-up:** What's `__init__.py` for? **Answer:** It marks a folder as a package and runs when the package is imported. It's often empty, or it makes the most important functions available directly.

---

**Question 3: What's a circular import, and how do you solve it?**

**Answer:** Two modules import each other. When the second one starts loading, the first one isn't finished yet, so the names are still missing. The clean solution is to move what both need to a third module.

**Why it matters:** It's usually a sign that the responsibilities aren't clearly divided.

**Real example:** `prompts.py` needs the model name from `client.py`, and `client.py` needs a prompt from `prompts.py`. The model name moves to `settings.py`, and both import it from there.

**Follow-up:** Is an import inside a function a solution? **Answer:** It works, because the import then runs later. But it hides the problem, so use it only as a temporary fix.

## Quick revision

| Code | Meaning |
|---|---|
| `import math` | The whole module, use it as `math.ceil` |
| `from math import ceil` | Only this one name |
| `import numpy as np` | A shorter name, only for the usual abbreviations |
| `python -m my_app.main` | Start a module in a package |
| `sys.path` | The folders in which Python looks |

## Quick self-check

1. When does the code under `if __name__ == "__main__":` run?
2. Your file `random.py` contains `import random`. What goes wrong?
3. In which order do the imports go?

<details>
<summary>Answers</summary>

1. Only when the file is started directly, not when it's imported.
2. Python finds your own file first, so the functions of the real module are missing. Rename the file and delete `__pycache__`.
3. Standard library, installed libraries, your own modules.

</details>

## Resources

- [Modules](https://docs.python.org/3/tutorial/modules.html): the official tutorial, with packages
- [`__main__`](https://docs.python.org/3/library/__main__.html): the idiom explained in detail
- [The Python standard library](https://docs.python.org/3/library/index.html): everything that comes with Python

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Functions and modules.

**Previous:** [7: Scope, lambda and functions as values](07_scope_and_lambda.md) · **Next:** [9: Comprehensions](../topic_03_data_and_errors/09_comprehensions.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_02_functions_and_modules/08_modules_and_packages.md)*
