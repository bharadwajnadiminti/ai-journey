# 11: Files and paths

**[Topic 3: Data and errors](../README.md#topic-3-data-and-errors)** · **Sub-topic 11 of 19** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [10: Exceptions](10_exceptions.md) · **Next:** [12: JSON and JSONL](12_json_and_jsonl.md)

---

## Overview

When a program ends, everything in its variables is gone. Files are the simplest way to keep something. This sub-topic shows how to read and write them safely, and how to deal with folders and paths.

**After this sub-topic you can**

- read and write text files with `with open(...)`
- choose the right mode, and not delete a file by accident
- use `pathlib` for paths, on Windows as well as on a Linux server
- process a whole folder

**Why an AI Engineer needs it:** a RAG system begins with a folder full of documents. Prompts are stored as text files so that they can be changed without touching the code. And every evaluation writes a report to a file that you can compare with next week's.

```mermaid
flowchart LR
    D["Folder with documents<br/>.txt, .md"] --> R["read_text"]
    R --> C["clean and cut<br/>into passages"]
    C --> W["write the result<br/>to a new folder"]
    C --> L["append one line<br/>to the log"]
```

**How to read this diagram**

This is the first half of nearly every RAG application. Read it from left to right.

1. **A folder with documents,** such as `.txt` and `.md` files.
2. **`read_text`** reads one file and gives you its content as a string.
3. **Clean and cut:** unnecessary spaces are removed, and the text is divided into passages that are small enough for a search.
4. **Two arrows lead away from there.** The result is written to a **new** folder, so that the original files stay untouched. And one line per file is added to a log, for example the name and the number of passages.

Because of the log, you know afterwards which files were processed. If the program stops after 300 of 1,000 files, you don't have to start again from the beginning.

## 1. Why files?

So far everything vanished when the program ended. Files let you **save** data and **load** it later: prompts, datasets, eval results, logs, config.

## 2. Opening a file: `with open(...)`

```python
with open("notes.txt", "w", encoding="utf-8") as f:
    f.write("Hello file\n")
```

Piece by piece:
- `open("notes.txt", "w", encoding="utf-8")` opens the file.
  - `"notes.txt"` is the path (here: in the folder you run the script from).
  - `"w"` is the **mode** (write).
  - `encoding="utf-8"` says how to turn text into bytes. **Always pass it on Windows**, otherwise characters like ₹ or emojis can break.
- `as f` gives the open file a name, `f`.
- Everything indented under `with` can use `f`.
- When the indented block ends, Python **closes the file automatically**, even if an error happened inside.

You don't have to remember `close()`. That's the whole point of `with`: the closing is guaranteed by Python and not by your attention.

The old way (avoid it):
```python
f = open("notes.txt", "w", encoding="utf-8")
f.write("Hello\n")
f.close()          # easy to forget, and skipped entirely if an error happens before it
```

## 3. File modes

| Mode | Meaning | If the file exists | If it doesn't exist |
|---|---|---|---|
| `"r"` | read (default) | reads it | `FileNotFoundError` |
| `"w"` | write | **wipes it**, starts empty | creates it |
| `"a"` | append | adds to the end | creates it |
| `"x"` | create | `FileExistsError` | creates it |

`"w"` deletes what was there. Use `"a"` when you want to add to an existing file (like a log).

```mermaid
flowchart TB
    A{"What do you want to do?"} -->|"read"| R["'r'<br/>error if the file is missing"]
    A -->|"write"| W{"What if there's<br/>already something in it?"}
    W -->|"replace everything"| WW["'w'<br/>empties the file immediately"]
    W -->|"add at the end"| AA["'a'"]
    W -->|"never overwrite"| X["'x'<br/>error if it exists"]
```

**How to read this diagram**

The letters in quotes are the second argument of `open`. Start at the diamond on the top.

1. **You want to read:** `'r'`. If the file doesn't exist, you get an error, and that's a good thing.
2. **You want to write:** then the second question matters. What should happen to the content that's already there?
3. **Replace everything:** `'w'`. Be careful: the file is emptied the moment you open it, even if you never write anything afterwards.
4. **Add at the end:** `'a'`, for append. That's right for logs and for results that arrive one after the other.
5. **Never overwrite:** `'x'`. If the file exists, you get an error instead of losing data.

**The usual mistake:** `'w'` inside a loop. Every round empties the file again, and in the end only the last result is in it.

## 4. Writing

```python
prompts = ["What is RAG?", "Explain embeddings", "Why chunk documents?"]

with open("prompts.txt", "w", encoding="utf-8") as f:
    for p in prompts:
        f.write(p + "\n")       # write does NOT add a newline for you
```
`write()` writes exactly the string you give it. Forget the `"\n"` and everything ends up on one line.

Appending one more line later:
```python
with open("prompts.txt", "a", encoding="utf-8") as f:
    f.write("What is an agent?\n")
```

## 5. Reading

Three common ways:

```python
# 1. The whole file as one string
with open("prompts.txt", "r", encoding="utf-8") as f:
    text = f.read()
print(text)

# 2. Line by line (best for big files: only one line in memory at a time)
with open("prompts.txt", encoding="utf-8") as f:
    for line in f:
        print(line.strip())     # each line ends with "\n", strip removes it

# 3. All lines as a list
with open("prompts.txt", encoding="utf-8") as f:
    lines = f.read().splitlines()   # ['What is RAG?', 'Explain embeddings', ...]
```

Clean lines and skip blanks, with a comprehension from [09: Comprehensions](09_comprehensions.md):
```python
with open("prompts.txt", encoding="utf-8") as f:
    prompts = [line.strip() for line in f if line.strip()]
```

## 6. Paths and pathlib (the modern way)

```python
from pathlib import Path

data_dir = Path("data")
data_dir.mkdir(exist_ok=True)         # create the folder if it isn't there

file_path = data_dir / "prompts.txt"  # "/" joins paths, works on Windows too
print(file_path)                      # data\prompts.txt on Windows

file_path.write_text("line 1\nline 2\n", encoding="utf-8")
content = file_path.read_text(encoding="utf-8")

file_path.exists()      # True
file_path.name          # 'prompts.txt'
file_path.suffix        # '.txt'
file_path.stem          # 'prompts'

for p in data_dir.glob("*.txt"):     # every .txt file in the folder
    print(p.name)
```
`Path` handles Windows backslashes vs Mac/Linux slashes for you. Prefer it over building paths with strings.

**Relative paths depend on where you run the script from.** `open("data.txt")` looks in your terminal's current folder, not necessarily the script's folder. To always mean "next to this script":
```python
HERE = Path(__file__).parent
data_file = HERE / "data.txt"
```

```text
path = Path("data/reports/leave_2026.pdf")

data/reports/leave_2026.pdf
|----------| |--------||--|
 .parent       .stem   .suffix
             |------------|
                 .name
```

**How to read this diagram**

The path stands in the middle, and the lines below it show which part each name returns.

1. **`.parent`** is the folder in which the file lies: `data/reports`.
2. **`.stem`** is the file name without the ending: `leave_2026`.
3. **`.suffix`** is the ending with the dot: `.pdf`.
4. **`.name`** is both together: `leave_2026.pdf`.

A typical use: you read `leave_2026.pdf` and want to save the text under the same name with a different ending. Then you write `out_folder / f"{path.stem}.txt"`. You don't need to cut any strings by hand, and it works on Windows as well as on a Linux server, although the two write their paths differently.

## 7. Files + exceptions together

```python
from pathlib import Path

def load_prompts(path):
    """Read non-empty lines from a text file. Return [] if the file is missing."""
    try:
        with open(path, encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"{path} not found, starting with no prompts")
        return []

load_prompts("does_not_exist.txt")   # prints the message, returns []
```

## 8. Writing safely: first a temporary file, then rename

If the program stops in the middle of writing, you're left with half a file. The old version is gone, and the new one is broken. The way around it takes two steps:

```python
from pathlib import Path

def save_safely(path: Path, text: str) -> None:
    """Write to a temporary file first, then replace the real one."""
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    temporary.replace(path)

report = Path("report.txt")
save_safely(report, "accuracy: 0.91\n")
print(report.read_text(encoding="utf-8").strip())     # accuracy: 0.91
print(Path("report.txt.tmp").exists())                 # False
```

`replace` swaps the file in a single step. So at any moment, there's either the complete old version or the complete new one, and never half of it.

```mermaid
flowchart LR
    A["write everything into<br/>report.txt.tmp"] --> B{"finished without<br/>an error?"}
    B -->|"yes"| C["rename to report.txt<br/>in one step"]
    B -->|"no, crashed"| D["the old report.txt<br/>is still complete"]
```

**How to read this diagram**

Read it from left to right. The aim is that `report.txt` is never half finished.

1. **You write into a different file first,** `report.txt.tmp`. The real one isn't touched during this time.
2. **The diamond:** did the writing finish without an error?
3. **Yes:** the temporary file is renamed to `report.txt`. Renaming is one single step for the operating system. Either it has happened or it hasn't.
4. **No, the program crashed:** only the temporary file is broken. The old `report.txt` is still complete.

If you wrote straight into `report.txt`, the old content would be gone right at the beginning. A crash after half the lines would leave you with a broken file, and the next program would read it without noticing.

## 9. Walking through a folder

`glob` finds the files in one folder, `rglob` also looks in all the folders below it:

```python
docs = Path("docs")
(docs / "hr").mkdir(parents=True, exist_ok=True)
(docs / "faq.md").write_text("How do I reset my password?", encoding="utf-8")
(docs / "hr" / "leave.md").write_text("Employees get 24 days of leave.", encoding="utf-8")

print([p.name for p in sorted(docs.glob("*.md"))])       # ['faq.md']
print([p.name for p in sorted(docs.rglob("*.md"))])      # ['faq.md', 'leave.md']

for path in sorted(docs.rglob("*.md")):
    print(path.relative_to(docs).as_posix(), path.stat().st_size, "bytes")
# faq.md 27 bytes
# hr/leave.md 31 bytes
```

- `parents=True` creates the folders above it as well, if they're missing.
- Use `sorted(...)`, because the order of `glob` depends on the operating system. Without it, a run on the server can give different results from a run on your computer.
- `relative_to` gives you the path from the starting folder. That's a good ID for a document.

## 10. Where this shows up in AI work

- Loading documents to chunk and embed for RAG.
- Saving prompts as `.txt` files so they can be edited without touching code.
- Reading eval datasets and writing eval reports.
- Logs: appending one line per request.

## How an AI Engineer uses this

Prompts belong in files. Then a colleague from another department can improve the text, and Git shows exactly what changed between two versions.

```python
prompts = Path("prompts")
prompts.mkdir(exist_ok=True)
(prompts / "answer_v1.txt").write_text(
    "Answer only from the context.\n\nContext:\n{context}\n\nQuestion: {question}\n",
    encoding="utf-8",
)

def load_prompt(name: str) -> str:
    path = prompts / f"{name}.txt"
    if not path.exists():
        available = ", ".join(sorted(p.stem for p in prompts.glob("*.txt")))
        raise FileNotFoundError(f"no prompt called {name!r}, available: {available}")
    return path.read_text(encoding="utf-8")

prompt = load_prompt("answer_v1").format(context="24 days of leave", question="How much leave?")
print(prompt.splitlines()[-1])          # Question: How much leave?
```

The version is part of the file name. In the log, you then note `answer_v1` for every request. If the answers get worse next month, you can see which prompt was responsible.

## Common mistakes

- Opening a file with `"w"` when you meant `"a"`, and wiping it.
- Forgetting `"\n"` with `write()`.
- Leaving out `encoding="utf-8"` on Windows.
- Building paths with `"folder\\" + name`. That only works on Windows. Use `Path("folder") / name`.
- Relying on the order in which `glob` returns the files.
- Reading a file of several gigabytes with `read()`. Go through it line by line.

## Interview questions with answers

**Question 1: Why do you open files with `with`?**

**Answer:** Because the file is then closed in every case, even if an error happens in the block. Without `with`, you'd have to write `try` and `finally` yourself.

**Why it matters:** What you write often stays in memory first and only reaches the disk when the file is closed. And an operating system allows only a limited number of open files.

**Real example:** A service opened a log file for each request and forgot to close it. After a few hours, every request failed with "Too many open files".

**Follow-up:** What works in the same way? **Answer:** Database connections, HTTP clients and locks. All of them are context managers.

---

**Question 2: Your script works on your computer, but on the server it says `FileNotFoundError`. What do you check?**

**Answer:** From which folder the program is started. A relative path refers to the current folder and not to the folder of the script. I'd build the path from `Path(__file__).parent`, or take it from a setting.

**Why it matters:** This is one of the most common mistakes when a program is run on a server for the first time.

**Real example:** A scheduled job starts in the home folder of the server, so `open("prompts.txt")` looks there and finds nothing.

**Follow-up:** What else can be different there? **Answer:** Linux distinguishes between upper and lower case. `Prompts.txt` and `prompts.txt` are two different files there.

---

**Question 3: How do you process a file that's larger than the memory?**

**Answer:** Line by line with `for line in file`. Only one line is in memory at a time. I write the results to a second file at the same time, instead of collecting them in a list.

**Why it matters:** `read()` and `readlines()` load everything at once and can stop the server.

**Real example:** A log file with 30 GB is searched for errors. Line by line, the program needs only a few megabytes of memory.

**Follow-up:** What if the file has no lines, such as a very large PDF? **Answer:** Then you read it in blocks with `file.read(size)`, or you use a library that goes through it page by page.

### More questions, short answers

1. **Why use `with` to open files?** It closes the file automatically, even if an error happens.

## Quick revision

| Task | Code |
|---|---|
| Read everything | `path.read_text(encoding="utf-8")` |
| Read line by line | `for line in file:` |
| Write a new file | mode `"w"`, deletes the old content |
| Add at the end | mode `"a"` |
| Join paths | `Path("data") / "file.txt"` |
| Next to the script | `Path(__file__).parent / "file.txt"` |
| All files in a folder | `sorted(folder.rglob("*.md"))` |

## Quick self-check

1. Which mode do you use to add a line to the end of an existing log file?
2. What does mode `"w"` do with an existing file?
3. What's the difference between `glob("*.md")` and `rglob("*.md")`?
4. What do `.stem` and `.suffix` give for `report.txt`?

<details>
<summary>Answers</summary>

1. `"a"` (append).
2. It deletes the content as soon as the file is opened.
3. `rglob` also looks in all the folders below.
4. `report` and `.txt`.

</details>

## Resources

- [Reading and writing files](https://docs.python.org/3/tutorial/inputoutput.html#reading-and-writing-files): the official tutorial
- [pathlib](https://docs.python.org/3/library/pathlib.html): everything that `Path` can do
- [open](https://docs.python.org/3/builtins/functions.html#open): all the modes and options

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Data and errors.

**Previous:** [10: Exceptions](10_exceptions.md) · **Next:** [12: JSON and JSONL](12_json_and_jsonl.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_03_data_and_errors/11_files_and_paths.md)*
