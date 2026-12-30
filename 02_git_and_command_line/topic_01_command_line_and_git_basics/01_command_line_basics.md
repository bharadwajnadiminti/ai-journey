# 1: Command line basics

**[Topic 1: Command line and Git basics](../README.md#topic-1-command-line-and-git-basics)** · **Sub-topic 1 of 8** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [Debugging (Python basics)](../../01_python_basics/topic_05_environments_and_debugging/19_debugging.md) · **Next:** [2: Git basics](02_git_basics.md)

---

## Overview

The command line is a window where you type a command and the computer runs it. VS Code has one built in: open it from the menu **Terminal > New Terminal**. On Windows, the program inside it is usually **PowerShell**. On Linux servers, in Docker containers and in AWS CloudShell, it's **Bash**. On a Mac, it's **zsh**, which understands nearly the same commands as Bash.

You've already used it to start programs with `python ex1.py`. In this sub-topic, you'll learn to move around, look at files, set environment variables and connect commands with each other.

**After this sub-topic you can**

- move through folders and work with files without the mouse
- explain what a path, an argument and an option are
- set an environment variable and read it in Python
- connect commands and search a log file
- find out why a command isn't found
- use the commands in these notes on Windows, Mac and Linux

**Why an AI Engineer needs it:** servers have no desktop. When your RAG service runs on AWS and answers slowly, you connect to it and get a black window with a blinking cursor. Git, Docker, uv, pytest and the AWS tools are all used from here. Coding agents work here too, so you need to understand the commands they suggest before you allow them.

## 1. What happens when you press Enter

```mermaid
flowchart LR
    A["You type<br/>python ex1.py --fast"] --> B["The shell splits it<br/>at the spaces"]
    B --> C["It looks for a program<br/>called python"]
    C --> D["It starts the program and<br/>passes on the rest"]
    D --> E["The program writes text<br/>into the window"]
```

**How to read this diagram**

You type `python ex1.py --fast`. Between pressing Enter and seeing the output, five things happen. Read from left to right.

1. **You type a line of text.** Nothing has happened yet.
2. **The shell splits it at the spaces.** Now there are three parts: `python`, `ex1.py` and `--fast`. That's why a file name with a space in it needs quotes.
3. **It takes the first part and looks for a program with this name.** If it finds none, you get "command not found".
4. **It starts the program and passes on the other parts.** In Python, you find them in `sys.argv`.
5. **The program writes text into the window.**

This helps you with error messages. If the shell complains, the problem is in steps 2 or 3. If you see a Python traceback, the shell has already done its work.

The **shell** is the program that reads your commands. PowerShell and Bash are two different shells. Take this command apart:

```text
python   ex1.py   --model small
|        |        |
program  argument option with a value
```

- The first word is the program that should run.
- Everything after it is passed to the program as text. These words are called **arguments**.
- Words that begin with `-` or `--` are **options**. They change how the program behaves. `--help` works for almost every program and prints its options.

If an argument contains spaces, put it in quotation marks. Without them, `python ask.py How many days` passes three arguments, and with them, `python ask.py "How many days"` passes one.

## 2. Where am I? Moving through folders

The shell is always **in** a folder, the current folder. Every file name you type is searched from there. That's why `python ex1.py` gives "No such file or directory" when you're in the wrong folder, although the file exists.

| What you want | PowerShell (Windows) | Bash (Linux, Mac) |
|---|---|---|
| Show the current folder | `pwd` | `pwd` |
| List the files | `ls` | `ls -la` |
| Go into a folder | `cd data` | `cd data` |
| Go one folder up | `cd ..` | `cd ..` |
| Go to your own user folder | `cd ~` | `cd ~` |
| Go back to where you were | `cd -` | `cd -` |

There are two ways to write a path:

- An **absolute path** starts at the top: `C:\Users\asha\ai-journey` on Windows, `/Users/asha/ai-journey` on a Mac, or `/home/asha/ai-journey` on Linux. It works from everywhere.
- A **relative path** starts in the current folder: `exercises\ex1.py`. A single dot means "here", and two dots mean "one folder up".

Two things save a lot of time. Press the **Tab** key after the first letters of a name and the shell completes it, including names with spaces. Press the **arrow up** key to get your earlier commands back.

Windows writes paths with `\`, and Mac and Linux with `/`. PowerShell accepts both. In Python code, use `pathlib`, which takes care of it ([Files and paths](../../01_python_basics/topic_03_data_and_errors/11_files_and_paths.md)).

**Paths in a picture.** You're in `ask-docs`:

```text
projects/                    ..             one level up
  ask-docs/                  .              here
    main.py                  main.py
    data/
      leave.pdf              data/leave.pdf
  other-project/             ../other-project
```

**How to read this diagram**

On the left are the folders, and on the right is how you write them. You're standing in `ask-docs`.

1. **`.`** is the folder in which you are now.
2. **`main.py`** lies directly in it, so its name is enough.
3. **`data/leave.pdf`** goes one level down into the folder `data`, and there to the file.
4. **`..`** is the folder one level up, here `projects`.
5. **`../other-project`** goes up first and then down into the neighbouring folder.

All of these paths are **relative**. They depend on where you're standing. If you start your program from `projects` and not from `ask-docs`, `data/leave.pdf` no longer exists from there. That's the most common reason for "file not found", although the file is there. First check with `pwd` where you are.

## 3. Files and folders

| What you want | PowerShell (Windows) | Bash (Linux, Mac) |
|---|---|---|
| Create a folder | `mkdir data` | `mkdir -p data/raw` |
| Create an empty file | `ni notes.txt` | `touch notes.txt` |
| Show a file | `cat notes.txt` | `cat notes.txt` |
| Show the first 5 lines | `cat log.txt -Head 5` | `head -n 5 log.txt` |
| Show the last 5 lines | `cat log.txt -Tail 5` | `tail -n 5 log.txt` |
| Follow a file while it grows | `cat log.txt -Wait` | `tail -f log.txt` |
| Copy | `cp a.txt b.txt` | `cp a.txt b.txt` |
| Move or rename | `mv a.txt b.txt` | `mv a.txt b.txt` |
| Delete a file | `rm a.txt` | `rm a.txt` |
| Delete a folder with everything in it | `rm -Recurse old` | `rm -r old` |

`rm` doesn't use the recycle bin. What you delete here is gone. So before you delete a folder, run `ls` on exactly the same path first and check what's inside. Be especially careful with commands that contain a `*`, which means "everything that fits": `rm *.tmp` deletes all files that end in `.tmp`, but with one wrong space, `rm * .tmp` deletes all files.

## 4. Environment variables

An **environment variable** is a name with a value that the shell passes on to every program it starts. This is how a program gets settings that don't belong in the code, above all API keys.

**Windows (PowerShell):**

```powershell
$env:LLM_API_KEY = "test-123"
python show_key.py
```

**Mac and Linux:**

```bash
export LLM_API_KEY="test-123"
python show_key.py
```

In Python, you read it with `os.environ`:

```python
import os

os.environ["LLM_API_KEY"] = "test-123"      # here only so that the example runs alone

key = os.environ.get("LLM_API_KEY", "")
print("Key found, length:", len(key))       # Key found, length: 8
```

The example prints the length, never the key itself. Whatever a program prints ends up in log files, and log files are read by many people.

The value belongs only to this window and to the programs started from it. If you open a second terminal, the variable doesn't exist there. This is the usual reason for "it worked a minute ago". For projects, you keep such settings in a `.env` file that isn't put into Git. [Environments, uv and logging](../../01_python_basics/topic_05_environments_and_debugging/18_environments_uv_logging.md) shows how to load it.

## 5. PATH, or why a command isn't found

When you type `python`, the shell has to find the program. It looks through a list of folders, from the first to the last. This list is itself an environment variable and is called `PATH`.

With the first line, you see this list, one folder per line. The second line tells you which `python` will be started:

**Windows (PowerShell):**

```powershell
$env:PATH -split ";"
(Get-Command python).Source
```

**Mac and Linux:**

```bash
echo "$PATH" | tr ":" "\n"
which python
```

Two common problems have their cause here:

- **"The term 'uv' is not recognized"**: the program isn't installed, or its folder isn't in `PATH`. After an installation, close the terminal and open a new one, because an open window keeps its old list.
- **The wrong Python runs**: several versions are installed and the first one in the list wins. When you activate a virtual environment, its folder is put at the front of `PATH`. That's really all that "activating" does, and it's why `Get-Command python` shows a different place afterwards.

```mermaid
flowchart LR
    A["you type: python"] --> B{"in the first folder<br/>of PATH?"}
    B -->|"yes"| R["start it"]
    B -->|"no"| C{"in the second one?"}
    C -->|"yes"| R
    C -->|"no"| D{"... in the last one?"}
    D -->|"yes"| R
    D -->|"no"| E["command not found"]
```

**How to read this diagram**

`PATH` is a list of folders. When you type `python`, the shell goes through it from left to right.

1. **Is there a program called `python` in the first folder?** If yes, it's started, and the search is over.
2. **If not, it looks in the second one,** and so on.
3. **If it isn't even in the last one,** you get "command not found".

So this message doesn't mean that the program isn't installed. It only means that it isn't in any of these folders.

The first match wins. When a `.venv` is switched on, its folder is put at the very front of the list, and that's why `python` then means the one of your project. To see which one is used, type `which python` (in PowerShell: `Get-Command python`).

## 6. Connecting commands

Every command writes text. You can send this text into a file, or into the next command.

| Sign | Meaning | Example |
|---|---|---|
| `>` | Write into a file and replace what was there | `python report.py > report.txt` |
| `>>` | Append to a file | `python report.py >> report.txt` |
| `\|` | Pass the output to the next command | `cat app.log \| sls "ERROR"` |
| `2>` | Write only the error messages into a file | `python report.py 2> errors.txt` |

The sign `|` is called a **pipe**. Say your service writes one line per request, and you want to know which errors occur most often. In Bash, you build the answer step by step:

```bash
grep "ERROR" app.log
grep "ERROR" app.log | wc -l
grep "ERROR" app.log | cut -d' ' -f3 | sort | uniq -c
```

The first line shows only the lines with ERROR. The second one counts them. The third one counts how many there are of each kind:

```text
     14 RateLimitError
      3 TimeoutError
```

Read the last command from left to right. `grep` keeps the lines with ERROR. `cut` splits each line at the spaces and keeps the third part, the name of the error. `sort` puts the same names next to each other. `uniq -c` counts neighbours that are the same. That's a `GROUP BY` with four small programs.

In PowerShell, commands pass on objects instead of text, so the same question looks like this:

```powershell
Select-String "ERROR" app.log | ForEach-Object { $_.Line.Split(" ")[2] } | Group-Object | Sort-Object Count -Descending
```

Don't learn these lines by heart. Learn the idea that small steps can be connected, and look up the details.

## 7. Did it work? Exit codes

Every program ends with a number that you normally don't see, the **exit code**. `0` means "everything went well" and any other number means "something went wrong".

**Windows (PowerShell):**

```powershell
python ex1.py
$LASTEXITCODE
```

**Mac and Linux:**

```bash
python ex1.py
echo $?
```

This looks like a small detail, but automation is built on it. When GitHub runs your tests after every push, it only looks at the exit code of `pytest`. If it's not 0, the check turns red. In your own scripts, you set it with `sys.exit(1)`:

```python
import sys

def check_accuracy(accuracy: float, minimum: float) -> int:
    print(f"accuracy {accuracy:.0%}, minimum {minimum:.0%}")
    return 0 if accuracy >= minimum else 1

code = check_accuracy(0.78, minimum=0.85)     # accuracy 78%, minimum 85%
print("exit code:", code)                     # exit code: 1
# in a real script:  sys.exit(code)
```

`&&` uses the exit code as well. `pytest && git push` only pushes if the tests have passed. It works in Bash and in PowerShell 7. The older PowerShell 5 that comes with Windows doesn't know it.

## 8. Working on another computer

To work on a server, you connect with `ssh`. In front of the `@` is the name of the user, and after it, the address of the server:

```shell
ssh ubuntu@203.0.113.10
```

After that, every command you type runs on the server until you type `exit`. Look at the beginning of the line (the prompt), which shows the name of the computer, before you delete or restart anything. Many real outages began with a command in the wrong window.

`Ctrl + C` stops the program that's running at the moment, for example a web server you started. It doesn't copy anything here.

## 9. The commands in these notes on Windows, Mac and Linux

Nearly all commands in these notes are the same on all three systems. They're written in one line, even if the line gets long, because every terminal continues a line in a different way. Copy the whole line and paste it.

Where something differs, you'll see two versions, one under **Windows (PowerShell)** and one under **Mac and Linux**. These are the differences that you'll meet again and again:

| What you want | Windows (PowerShell) | Mac and Linux |
|---|---|---|
| Set an environment variable, so that programs can read it | `$env:NAME = "value"` | `export NAME="value"` |
| Save something for yourself in this window | `$NAME = "value"` | `NAME="value"` |
| Use what you've saved | `$NAME` | `$NAME` |
| Send a request to an API | `curl.exe` | `curl` |
| Start Python outside a virtual environment | `py` | `python3` |
| Switch on a virtual environment | `.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |

Three more things help you to use the commands without surprises:

- **Words in capital letters such as `YOUR_BUCKET` are placeholders.** Replace them with your own value before you press Enter.
- **JSON goes into a file.** Every terminal treats quotation marks a little differently, so a long JSON text in a command often breaks. That's why the notes say "create a file called `rule.json`", and the command only gets the name of the file.
- **Comments on a Mac.** If you copy a line that has a comment after `#`, zsh takes the comment as a part of the command. Type `setopt interactivecomments` once in this window, and it ignores comments as Bash does.

## How an AI Engineer uses this

A colleague writes: "The assistant has been slow since this morning." You connect to the server and look:

```bash
cd /srv/support-bot
ls -la logs
tail -n 50 logs/app.log
grep "duration_ms" logs/app.log | wc -l
grep "RateLimitError" logs/app.log | head
```

1. You go into the folder of the service.
2. You look which log files there are and how big they are.
3. You read what happened last.
4. You count how many requests there were today.
5. You look whether the provider refuses requests.

After one minute you know that the provider refuses requests because the limit has been reached, and that each refused request is repeated three times. Nobody had to open a tool for it. The steps are always the same: where am I, what's there, what happened last, how often.

## Common mistakes

- Being in the wrong folder. If a file "doesn't exist", run `pwd` and `ls` first.
- Setting an API key with `$env:...` and then starting the program from another window.
- Writing `>` instead of `>>`. The first one deletes the old content of the file without asking.
- Copying a Bash command into PowerShell. `export`, `grep` and `\` at the end of a line don't work there. The tables in this sub-topic show the counterparts.
- Running a command from the internet, or from a coding agent, without knowing what it does. Read it from left to right first, as in section 6.

## Interview questions with answers

**Question 1: A service on a Linux server returns errors. You have only the terminal. What do you do?**

**Answer:** I look at whether the process is running and at the last lines of the log with `tail`. Then I search for errors with `grep` and count which kind occurs most often. I check the disk and the memory with `df -h` and `free -m`, because a full disk causes strange errors everywhere. Only when I have an idea of the cause do I change something.

**Why it matters:** The question shows whether you look first and act afterwards. Restarting at once may help for a moment, but it also destroys the traces.

**Real example:** An upload service failed for all users. The code was fine. `df -h` showed that the disk was full, because temporary PDF files were never deleted.

**Follow-up:** How do you follow the log while you test? **Answer:** With `tail -f app.log`. It keeps running and shows every new line until I stop it with `Ctrl + C`.

---

**Question 2: Why are API keys passed as environment variables and not written in the code?**

**Answer:** Code is shared: it's in Git, on the laptops of colleagues and in images. A key in there is known to all of them, and it stays in the history even after it's removed. An environment variable is set separately on each computer. So the same code can run with a test key on my laptop and with the real one in production.

**Why it matters:** Leaked keys are one of the most common and most expensive security problems in AI projects, because others can use them to call models at your cost.

**Real example:** A key in a public repository is often found by automatic scanners within minutes.

**Follow-up:** Are environment variables completely safe? **Answer:** No. Any program that runs in the same environment can read them, and they appear in crash reports if you're careless. In production, a secret store such as AWS Secrets Manager is better, because it controls and records the access.

### More questions, short answers

1. **What does a pipe do?** It passes the output of one program to the next one as its input.
2. **What's the difference between `>` and `>>`?** The first replaces the content of the file, the second adds to it.
3. **What does exit code 0 mean?** The program ended without an error.
4. **What is `PATH`?** The list of folders in which the shell looks for programs.

## Quick revision

| Task | Command |
|---|---|
| Where am I? | `pwd` |
| What's here? | `ls` |
| Go to a folder | `cd folder` |
| Last lines of a log | `tail -n 50 app.log` or `cat app.log -Tail 50` |
| Search | `grep "text" file` or `sls "text" file` |
| Set a variable | `export NAME=value` or `$env:NAME = "value"` |
| Which program will run? | `which python` or `Get-Command python` |
| Stop a program | `Ctrl + C` |

## Quick self-check

1. `python ex1.py` says "can't open file". The file exists. What do you check?
2. You set `$env:LLM_API_KEY` and it's empty in another window. Why?
3. What does `cat app.log | grep "Timeout" | wc -l` give you?

<details>
<summary>Answers</summary>

1. The current folder, with `pwd` and `ls`. The shell looks for the file from there.
2. The variable belongs to the window in which you set it, and to the programs started from it.
3. The number of lines that contain "Timeout".

</details>

## Resources

- [The Missing Semester: the shell](https://missing.csail.mit.edu/): a short, very practical course by MIT
- [PowerShell documentation](https://learn.microsoft.com/en-us/powershell/): all commands with examples
- [explainshell.com](https://explainshell.com/): paste a Bash command and see what each part does

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Command line and Git basics.

**Previous:** [Debugging (Python basics)](../../01_python_basics/topic_05_environments_and_debugging/19_debugging.md) · **Next:** [2: Git basics](02_git_basics.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2002_git_and_command_line/topic_01_command_line_and_git_basics/01_command_line_basics.md)*
