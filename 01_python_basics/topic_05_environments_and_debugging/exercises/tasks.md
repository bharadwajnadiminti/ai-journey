# Exercises for Topic 5: Environments and debugging

[All topics](../../README.md)

**Sub-topics:** [18: Environments, uv and logging](../18_environments_uv_logging.md) · [19: Debugging](../19_debugging.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | Settings and logging | [18](../18_environments_uv_logging.md) | [`ex1.py`](ex1.py) |
| Exercise 2 | Your first uv project | [18](../18_environments_uv_logging.md) | [`ex2.md`](ex2.md) |
| Exercise 3 | Reading tracebacks | [19](../19_debugging.md) | [`ex3.py`](ex3.py) |
| Exercise 4 | Logs that a program can read | [18](../18_environments_uv_logging.md), [19](../19_debugging.md) | [`ex4.py`](ex4.py) |
| Bonus | A bug that doesn't crash | [19](../19_debugging.md) | [`bonus.py`](bonus.py) |

---

## Exercise 1: Settings and logging

**File:** [`ex1.py`](ex1.py) · **Sub-topics:** [18](../18_environments_uv_logging.md)

Replace print with logging in a small program, and move the key from the code into the environment.

**The full task**

```text
The code below works, but it uses print for everything and has the key in the code.
Rewrite it.

1. load_settings() -> dict
     Reads LLM_API_KEY (required) and LLM_MODEL (default "small") from the environment.
     If the key is missing, raise a RuntimeError with a message that says which variable
     is missing and how to set it.

2. Set up logging ONCE, with time, level and name. Create a logger for this file.

3. process(replies)
     Turns each reply into a float. Choose the right level for each case:
       - DEBUG    for every single value
       - WARNING  for an empty reply, which is skipped
       - ERROR    for text that isn't a number, with the traceback (logger.exception)
       - INFO     at the end:  "5 replies: 3 ok, 1 empty, 1 broken"
     Returns the list of valid scores.

Then:
  1. Run it with level INFO, then with DEBUG. Write in a comment what's different.
  2. Show that the API key never appears in any log line, but its LENGTH may.
  3. Remove the key from the environment and show the error from load_settings.

Hints:
  - Set a test value with os.environ["LLM_API_KEY"] = "test-123", and remove it again
    with os.environ.pop("LLM_API_KEY").
  - logger.exception only makes sense inside an except block.
```

**Expected result**

- The last log line is "5 replies: 3 ok, 1 empty, 1 broken", and the result is [4.5, 3.0, 5.0].
- The key appears nowhere, neither in the code nor in the output.
- Without the key in the environment, the error says which variable is missing and how to set it.

---

## Exercise 2: Your first uv project

**File:** [`ex2.md`](ex2.md) · **Sub-topics:** [18](../18_environments_uv_logging.md)

Create a project that somebody else can start with a single command.

**The full task**

```text
Do this OUTSIDE the repo, in a folder of your own.

1. Create a project with:  uv init token-report
2. Add httpx as a normal package, and pytest as a development package.
3. Look at pyproject.toml and uv.lock. What's the difference between the two?
4. Write main.py: it reads a text from the command line and prints the number of words and an
   estimate of the tokens (words * 1.3, rounded up).
5. Start it with:  uv run main.py "How many days of leave do I get?"
6. Delete the .venv folder completely. Run step 5 again. What happens?
7. Create a .gitignore that contains .venv and .env.

In this file, write down the commands you used, and answer in your own words:
  a. Which files belong in Git, and which don't?
  b. Why does uv.lock belong in Git, although nobody writes it by hand?
  c. What would you tell a colleague who installed a package with plain "pip install"?
```

**Hints**

- `uv add httpx` and `uv add --dev pytest`.
- `sys.argv[1]` holds the first word after the file name. The quotation marks make the question one single argument.

**Expected result**

- Step 6 works without any further command, because uv builds the environment again from the lock file.
- `httpx` is listed under `dependencies`, and `pytest` in the group for development.

---

## Exercise 3: Reading tracebacks

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [19](../19_debugging.md)

Four small functions crash. Find each cause from the traceback, before you look at the code.

**The full task**

```text
Each of the four functions below crashes with its test call.

For each one:
  1. Run ONLY its call and read the traceback from the bottom to the top.
  2. Write a comment with three lines:
        error:  the type and the message
        place:  the line in YOUR code where it happens
        cause:  why it happens, in one sentence
  3. Repair the CAUSE. Don't just put try/except around it.

One of the four is special: the line that crashes isn't the line that contains the mistake.
Write down which one it is and how you noticed.
```

**Hints**

- The last line of a traceback names the error. The lines above it show the way there.
- `list.append` changes the list. What does it return?

**Expected result**

- After the repair, the four calls give 200 (or a clear error for the misspelled key, which is also a good decision), a decision for the empty list, 2, and 4.0.

---

## Exercise 4: Logs that a program can read

**File:** [`ex4.py`](ex4.py) · **Sub-topics:** [18](../18_environments_uv_logging.md), [19](../19_debugging.md)

Write logs as JSON lines, and then answer questions with them.

**The full task**

```text
In production, nobody reads logs line by line. Programs search them. So each line becomes
one JSON object.

1. class JsonFormatter(logging.Formatter)
     format(record) returns one line of JSON with: time, level, name, message,
     and everything that was passed in with extra={"fields": {...}}
2. answer(request_id, question)
     - logs "request started" with request_id and the length of the question
     - waits a random 0.01 to 0.1 seconds, which plays the model call
     - raises a TimeoutError for about one in five requests
     - logs "request finished" with request_id and duration_ms, or logs the error with
       logger.exception
3. Send 30 requests and write the log to requests.jsonl.
4. Read the file again and print: how many failed, the average duration, and the slowest
   request_id.

Never write the question itself into the log, only its length. Explain why in a comment.
```

**Hints**

- `getattr(record, "fields", {})` reads what came in with `extra`.
- `random.seed(7)` at the beginning makes the result the same in every run.
- `self.formatException(record.exc_info)` turns the traceback into text.

**Expected result**

- Every line of requests.jsonl can be read with json.loads, also the ones with a traceback.
- The number of started requests is the number of finished ones plus the failed ones.

---

## Bonus: A bug that doesn't crash

**File:** [`bonus.py`](bonus.py) · **Sub-topics:** [19](../19_debugging.md)

The program runs without an error, and the result is still wrong. Find out why with a debugger.

**The full task**

```text
The program below compares two prompts on the same five questions. It says that prompt_b is
clearly better. The team has read the answers and doesn't believe it.

1. Work out by hand, on paper, what the two scores should be.
2. Set a breakpoint with breakpoint(), or in VS Code, and follow the values step by step.
   Don't use print.
3. There are TWO bugs. Describe each one: what did you expect, what did you see?
4. Repair them.
5. Write a test for each bug that would have found it.

In a comment, write down the commands of the debugger you used (n, s, p, c, ...).
```

**Hints**

- Look at `results` at the beginning of the second call.
- "Yes" and "yes" aren't the same text for Python. Are they the same answer for you?

**Expected result**

- prompt_a gets 1.0 and prompt_b gets 0.6.
