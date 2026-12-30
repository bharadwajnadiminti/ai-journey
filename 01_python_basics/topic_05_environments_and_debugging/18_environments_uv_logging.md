# 18: Environments, uv and logging

**[Topic 5: Environments and debugging](../README.md#topic-5-environments-and-debugging)** · **Sub-topic 18 of 19** · [All topics](../README.md) · [Exercises for Topic 5](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [17: Class methods, static methods and the MRO](../topic_04_oop/17_class_static_methods_mro.md) · **Next:** [19: Debugging](19_debugging.md)

---

## Overview

This sub-topic is about the first two questions that every team asks about your code. Does it also run on my computer? And how do we find out what happened last night at three? The answers are **environments** with fixed versions, and **logging**.

**After this sub-topic you can**

- set up a project with uv that runs the same way everywhere
- keep secrets out of your code
- write logs with the right level and without private data
- log an error together with its traceback

**Why an AI Engineer needs it:** AI libraries change every week, so a project without fixed versions breaks by itself. And if a user reports a bad answer from yesterday, only the log can tell you which documents were found and which prompt was used.

For the exercises of this topic, install the libraries once into the environment of this repo (with `.venv` switched on):

```shell
pip install pytest httpx pydantic pydantic-settings
```

## Warm-up quiz (answer before reading on)

1. What does `@timed` above `def ask():` do, written without the `@`?
2. `gen = (x * 2 for x in [1, 2])`. What does `sum(gen)` give the first time, and what the second?
3. Why does a dataclass refuse `tags: list = []`?

<details>
<summary>Answers</summary>

1. `ask = timed(ask)`.
2. 6, then 0. A generator can only be used once.
3. All objects would share the same list. The right way is `field(default_factory=list)`.

</details>

## The big picture

There's a big difference between code that works on your laptop and code that a team can rely on. The five tools in the next four sub-topics close that gap. Each one answers a question that somebody will ask you sooner or later:

```mermaid
flowchart TD
    C["Your code works<br/>on your laptop"] --> A["Does it run on my computer too?<br/>uv and lock file"]
    A --> B["What happened last night at 3?<br/>logging"]
    B --> T["Does it still work after your change?<br/>pytest"]
    T --> P["What if the model returns nonsense?<br/>Pydantic"]
    P --> H["What if the service doesn't answer?<br/>httpx with timeout and retry"]
    H --> R["Code that a team can rely on"]
```

**How to read this diagram**

Read it from top to bottom. Your code works on your laptop, and that's only the beginning. Each box is a question that somebody will ask you later, and below it is the tool that answers it.

1. **Does it run on another computer?** uv and the lock file make sure that everybody has the same versions.
2. **What happened last night at 3?** You weren't there. Only the log knows.
3. **Does it still work after your change?** pytest tells you within seconds.
4. **What if the model returns nonsense?** Pydantic checks the data before your program uses it.
5. **What if the service doesn't answer?** With a timeout, you don't wait for ever, and with a retry, you try again.

At the bottom is the result: code that a team can rely on. This sub-topic deals with the first two boxes.

In interviews for people with some professional experience, it's often this part that decides, and not the knowledge of the newest model.

## 1. Why every project needs its own environment

Imagine two projects on your computer. The first one was built a year ago with version 1 of a library. The second needs version 3. If you install both into the same Python, only one version can be there. You install version 3, and the old project stops working.

The solution is a **virtual environment**: every project gets its own folder with its own libraries. They can't get in each other's way.

You've already used the built-in way of doing this:

**Windows (PowerShell):**

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
pip install httpx
```

**Mac and Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install httpx
```

- The first line creates the folder `.venv` with its own Python.
- The second line switches it on. You can see `(.venv)` in front of your prompt.
- After that, `pip install` installs only into this folder.

The folder `.venv` never goes into Git. It's large, and it can be created again at any time.

## 2. The second problem: "It works on my computer"

A colleague wants to run your project. They need the same libraries in the same versions. The classic solution is a list:

```shell
pip freeze > requirements.txt
pip install -r requirements.txt
```

This works, but it has a weakness. `pip freeze` writes down everything, including the 30 libraries that your 3 libraries need. After half a year, nobody knows which ones you really wanted.

## 3. uv: one tool for all of this

**uv** is a newer tool that takes over all these jobs: installing Python, creating environments, installing libraries and writing down the exact versions. It's very fast, and many teams have switched to it.

Install it once. On Windows, one of these two lines is enough:

```powershell
winget install --id=astral-sh.uv -e
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

On Mac and Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then close the terminal and open a new one, so that it finds the new program. From here on, all commands are the same on every system.

Then start a project:

```shell
uv init ask-docs
cd ask-docs
uv add httpx pydantic
uv add --dev pytest ruff
uv run ask-docs
```

What happens there?

- `uv init` creates a folder with the basic files. Your code goes into `src/ask_docs/`.
- `uv add` installs a library **and** writes it into the project file.
- `uv add --dev` is for tools that only you need while developing, not the finished application.
- `uv run` runs something in the right environment. You don't have to activate anything any more.

If you only want a simple folder with a `main.py`, use `uv init --no-package my-script`.

## 4. The two files that matter

**`pyproject.toml`** is what you **want**:

```toml
[project]
name = "ask-docs"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
    "httpx>=0.29.0",
    "pydantic>=2.14.4",
]

[dependency-groups]
dev = [
    "pytest>=9.2.0",
]
```

Only your own libraries are listed there, not the ones they bring along. It's short, and everybody understands it.

**`uv.lock`** is what you **got**: the exact version of every single library, including the indirect ones. You never edit it by hand.

Both files go into Git. A colleague then only needs one command:

```shell
uv sync
```

And they have exactly the same environment as you. The same command runs in your Docker image and in the CI pipeline. This is how you prevent "it works on my computer".

To move an existing project over: `uv init` in the folder, then `uv add -r requirements.txt`.

```mermaid
flowchart LR
    A["pyproject.toml<br/>what you want<br/>httpx, at least 0.29"] -->|"uv lock"| B["uv.lock<br/>what you got<br/>exact versions of everything"]
    B -->|"uv sync"| C[".venv on your computer"]
    B -->|"uv sync"| D[".venv of a colleague"]
    B -->|"uv sync"| E[".venv on the server"]
```

**How to read this diagram**

Read it from left to right, from your wish to the finished installation.

1. **`pyproject.toml`** contains what you **want**. You write it yourself, or `uv add` does it for you. "httpx, at least 0.29" leaves some room.
2. **`uv lock`** works out which versions fit together and writes the result into **`uv.lock`**. Here, every library has one exact version, including the ones that your libraries need themselves.
3. **`uv sync`** reads the lock file and installs exactly that into `.venv`. On your computer, on a colleague's and on the server, the result is the same.

Without the lock file, your colleague would perhaps get a newer version next month, and it would break only on their computer.

Both files go into Git, `.venv` never does. It's large, and everybody can create it again in seconds.

## 5. Secrets don't belong in the code

An API key in the code ends up on GitHub sooner or later. Bots search there for keys around the clock. So the key goes into an **environment variable**, and the code reads it from there:

```python
import os

os.environ["LLM_API_KEY"] = "test-key"        # only for this example
key = os.environ["LLM_API_KEY"]               # KeyError if it's missing
model = os.environ.get("LLM_MODEL", "small")  # with a default
print(model)   # small
```

On your own computer, you put them in a file called `.env`, and this file is in `.gitignore`:

```text
LLM_API_KEY=your-key-here
LLM_MODEL=small
```

`uv run --env-file .env ask-docs` loads it at the start. On a server, the values come from somewhere safe, such as AWS Secrets Manager.

## 6. What's wrong with `print`?

Nothing, as long as you're sitting in front of it. But when your program is running on a server at night, `print` is missing a lot of things:

- **When** did it happen?
- Is it **important**, or just information?
- **Where** in the code did it come from?
- How do I switch off the details without deleting 40 lines?

The `logging` module answers all four.

## 7. The basics

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("ask_docs")

logger.debug("chunk size is 500")                 # not shown
logger.info("index loaded")
logger.warning("model slow, trying again")
logger.error("no answer after 3 attempts")
```
Output:
```text
2026-12-22 21:45:10,123 INFO ask_docs: index loaded
2026-12-22 21:45:10,124 WARNING ask_docs: model slow, trying again
2026-12-22 21:45:10,124 ERROR ask_docs: no answer after 3 attempts
```

There are five levels, from unimportant to important:

| Level | Use it for | Example |
|---|---|---|
| `DEBUG` | Details for troubleshooting | "Found 5 chunks: ids 3, 8, ..." |
| `INFO` | Normal, important events | "Question answered in 2.1 s" |
| `WARNING` | Strange, but it goes on | "First attempt failed, retrying" |
| `ERROR` | A task has failed | "No answer for request 42" |
| `CRITICAL` | The whole program can't go on | "Database not reachable" |

`level=logging.INFO` means: show everything from `INFO` upwards. When you're looking for a bug, switch to `DEBUG`, and all the details appear. You don't change a single line in the rest of the code.

**The level is a filter.** Everything below it is dropped:

```text
DEBUG  <  INFO  <  WARNING  <  ERROR  <  CRITICAL

level=INFO         DEBUG is dropped     | INFO, WARNING, ERROR, CRITICAL appear
level=WARNING      DEBUG, INFO dropped  | WARNING, ERROR, CRITICAL appear
```

**How to read this diagram**

The first line sorts the levels from unimportant on the left to serious on the right. Below it are two settings.

1. **`level=INFO`:** think of it as a fence. Everything to the left of INFO is dropped, so only DEBUG. INFO and everything to the right of it appears.
2. **`level=WARNING`:** the fence stands further to the right. Now DEBUG and INFO are both dropped, and only problems appear.

You don't change your code for this. The lines `logger.debug(...)` stay where they are, and you only move the fence. While looking for a mistake, you set it to DEBUG and see everything. In operation, INFO is common, so that the important messages don't drown.

**The usual mistake:** without any setting, the fence stands at WARNING. Then your `logger.info(...)` lines seem to do nothing.

## 8. The right way in a real project

There are two rules.

**Rule 1: `basicConfig` is called once,** at the start of the program. Not in every file.

**Rule 2: every file gets its own logger** with this line at the top:

```python
logger = logging.getLogger(__name__)
```

`__name__` is the name of the file as a module, such as `ask_docs.search`. So you can see in every line where it came from.

Libraries do this too. httpx, for example, logs every request at the level `INFO`, including the address. If that's too much for you, make only this one quieter: `logging.getLogger("httpx").setLevel(logging.WARNING)`.

## 9. Logging errors properly

```python
def parse_score(text):
    try:
        return float(text)
    except ValueError:
        logger.exception("can't read the score %r", text)
        return None

parse_score("high")
```

`logger.exception` works like `logger.error`, but it adds the complete error message with the line numbers. Use it only inside an `except` block.

You may have noticed `%r` and the comma instead of an f-string. With `logger.debug("text: %s", text)`, the text is only put together if the line is really shown. With an f-string, that always happens. For most lines, the difference doesn't matter, but this is the usual style in professional code.

## 10. What never belongs in a log

API keys, passwords, tokens, and as a rule also the complete questions of your users. They might contain names, salaries or illnesses. Many people can read logs, and they're kept for a long time. Log the **length** of a question, the duration, the model and the number of tokens. That's nearly always enough to find a problem.

## 11. Logs that a program can read

A sentence such as `answered question in 1.2 seconds` is fine for people. But if you want to know the average over 10,000 requests, a program has to read the logs. That's why logs on a server have a fixed form. A simple one is `key=value`:

```python
import logging

class KeyValueFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        parts = {"level": record.levelname, "logger": record.name, "message": record.getMessage()}
        parts |= getattr(record, "details", {})
        return " ".join(f'{key}="{value}"' if " " in str(value) else f"{key}={value}" for key, value in parts.items())

assistant_logger = logging.getLogger("hr_assistant")
assistant_logger.propagate = False            # don't hand it on to other handlers as well
handler = logging.StreamHandler()
handler.setFormatter(KeyValueFormatter())
assistant_logger.addHandler(handler)
assistant_logger.setLevel(logging.INFO)

assistant_logger.info("question answered", extra={"details": {"request_id": "r-17", "seconds": 1.2, "tokens": 512}})
```

The output is one line:

```text
level=INFO logger=hr_assistant message="question answered" request_id=r-17 seconds=1.2 tokens=512
```

A **formatter** decides what a line looks like. Python hands it the **record**, which holds everything about this one message: the level, the name of the logger, the time and the text. Whatever you pass in with `extra` becomes an attribute of the record, here `record.details`.

On most servers, you'll see the same information as **JSON**, with one object per line:

```json
{"level": "INFO", "logger": "hr_assistant", "message": "question answered", "request_id": "r-17", "seconds": 1.2, "tokens": 512}
```

JSON is more to type for people, but every programming language can read it without special rules for spaces and quotation marks. You'll write the formatter for it yourself in [the exercises for Environments and debugging](exercises/tasks.md). The way is the same as above.

In a tool such as CloudWatch, you can then ask for "all the requests with more than 5 seconds" or "everything about `r-17`". The `request_id` is the most important field. All the lines that belong to one request carry the same ID, so you can follow its whole way through the application.

## How an AI Engineer uses this

For every answer, note exactly what you'd need to understand a complaint later, and nothing beyond that:

| Log it | Don't log it |
|---|---|
| Request ID, time, user ID in a form that can't be traced back | Name, e-mail address, phone number |
| Model and version of the prompt | API keys, tokens, passwords |
| Names and scores of the documents found | The full text of confidential documents |
| Tokens for input and output, seconds | The complete question, unless it's been agreed on |
| Type of the error with its traceback | Request headers, because they contain the key |

```mermaid
flowchart LR
    U["A user complains:<br/>the answer at 14:05 was wrong"] --> R["Look for the request ID<br/>in the log"]
    R --> D["Which documents<br/>were found?"]
    R --> P["Which prompt version<br/>and which model?"]
    D --> C["You know the cause<br/>without guessing"]
    P --> C
```

**How to read this diagram**

A user says: "The answer at 14:05 was wrong." You weren't there and can't repeat the moment. Read from left to right how the log helps.

1. **Look for the request ID.** Every request got its own number when it came in, and this number is in every log line that belongs to it. So out of thousands of lines, you get only those of this one request.
2. **Which documents were found?** (upper way) If the right one isn't among them, the search is to blame.
3. **Which prompt version and which model?** (lower way) Perhaps a new prompt had gone live at 14:00.
4. **Both together tell you the cause**, without guessing.

This only works if you wrote these things into the log beforehand. So think about it while building: what would I want to know if somebody complained tomorrow?

## Common mistakes

- Installing libraries without an environment, so into the Python of the whole computer.
- Committing `.venv` or `.env` to Git. If a key was in there, it isn't enough to delete it. You have to make it invalid and create a new one.
- Calling `logging.basicConfig` in several files.
- Naming your own file like a library: `logging.py`, `httpx.py`, `pydantic.py`. Then `import` finds your file instead of the library.
- Building log texts with f-strings: `logger.debug(f"found {big_list}")` creates the text even if DEBUG is switched off. Write `logger.debug("found %s", big_list)`.

## Interview questions with answers

**Question 1: What's the difference between `pyproject.toml` and `uv.lock`?**

**Answer:** In `pyproject.toml`, you write what the project needs directly, for example `httpx>=0.27`. `uv.lock` contains the exact version of everything, including the libraries that these libraries need. The tool writes it.

**Why it matters:** Only with the lock file does everybody get exactly the same environment. Without it, a new installation can bring a newer version that breaks something.

**Real example:** The tests pass on your computer and fail on the server, because a library was updated in between. With `uv sync` and the lock file, both have the same version.

**Follow-up:** Do both files belong in Git? **Answer:** Yes, both. `.venv` doesn't.

---

**Question 2: Why logging instead of `print`?**

**Answer:** Logs have a level, a time and a source, and you can switch details on and off without changing the code. They can also go to a file or a central system at the same time.

**Why it matters:** On a server, nobody looks at a terminal. What isn't in the log didn't happen, as far as the search for errors is concerned.

**Real example:** In normal operation, the level is INFO. When there's a problem, an environment variable sets it to DEBUG, and you see all the details without a new version of the program.

**Follow-up:** What does `logger.exception` do? **Answer:** It logs at the level ERROR and adds the traceback. It's meant for use inside an `except` block.

---

**Question 3: How do you deal with API keys?**

**Answer:** They come from environment variables, or from a secrets manager on a server. Locally, they're in a `.env` file that's listed in `.gitignore`. They never appear in the code or in the log.

**Why it matters:** Public repositories are searched for keys automatically. A leaked key is often misused within minutes.

**Real example:** A key was committed by accident and deleted in the next commit. It's still in the history of Git. The only solution is to revoke the key and create a new one.

**Follow-up:** How do you help new team members with this? **Answer:** With a file `.env.example` that contains all the names but no real values.

### More questions, short answers

1. **Why virtual environments?** So that every project has its own library versions and they don't get in each other's way.
2. **What's a lock file for?** It records the exact version of every library, including the indirect ones. So everybody, and also the server, gets the same environment.
3. **`print` or `logging`?** Logging has levels, a time and an origin, and can be configured from outside. For anything that runs on a server, use logging.

## Quick revision

| Command | What it does |
|---|---|
| `uv init my-app` | Create a new project |
| `uv add httpx` | Add a library and update the lock file |
| `uv add --dev pytest` | Only for development |
| `uv sync` | Set up the environment exactly as in the lock file |
| `uv run python main.py` | Run something in this environment |

| Level | For |
|---|---|
| DEBUG | Details for finding errors |
| INFO | Normal events: started, finished |
| WARNING | Strange, but it goes on |
| ERROR | Something didn't work |
| CRITICAL | The program can't go on |

## Quick self-check

1. Which file do you edit, and which never: `pyproject.toml`, `uv.lock`?
2. The level is `WARNING`. Does `logger.info("...")` appear?
3. Why does a request ID belong in every log line?

<details>
<summary>Answers</summary>

1. You edit `pyproject.toml` (or let `uv add` do it). uv writes `uv.lock`.
2. No. `INFO` is below `WARNING`.
3. So that you can find all the lines of one request, even when many run at the same time.

</details>

## Resources

- [uv: documentation](https://docs.astral.sh/uv/): installing it, projects and lock files
- [Logging HOWTO](https://docs.python.org/3/howto/logging.html): the official introduction
- [Logging cookbook](https://docs.python.org/3/howto/logging-cookbook.html): solutions for special cases
- [The Twelve-Factor App: Config](https://12factor.net/config): why settings belong in the environment

---

**Practise:** [the exercises for Topic 5](exercises/tasks.md) cover all the sub-topics of Environments and debugging.

**Previous:** [17: Class methods, static methods and the MRO](../topic_04_oop/17_class_static_methods_mro.md) · **Next:** [19: Debugging](19_debugging.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_05_environments_and_debugging/18_environments_uv_logging.md)*
