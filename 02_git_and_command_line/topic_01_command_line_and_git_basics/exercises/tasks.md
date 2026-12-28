# Exercises for Topic 1: Command line and Git basics

[All topics](../../README.md)

**Sub-topics:** [1: Command line basics](../01_command_line_basics.md) · [2: Git basics](../02_git_basics.md) · [3: Undoing changes safely](../03_undoing_changes.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Investigate a log file | [1](../01_command_line_basics.md) | [`ex1.md`](ex1.md), [`make_log.py`](make_log.py) | to do |
| Exercise 2 | Your first repository | [2](../02_git_basics.md) | [`ex2.md`](ex2.md) | to do |
| Exercise 3 | Break it and repair it | [3](../03_undoing_changes.md) | [`ex3.md`](ex3.md) | to do |
| Exercise 4 | A key in the history | [3](../03_undoing_changes.md), [1](../01_command_line_basics.md) | [`ex4.py`](ex4.py) | to do |
| Bonus | A check before every commit | [2](../02_git_basics.md), [3](../03_undoing_changes.md), [1](../01_command_line_basics.md) | [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Investigate a log file

**File:** [`ex1.md`](ex1.md), [`make_log.py`](make_log.py) · **Sub-topics:** [1](../01_command_line_basics.md)

Answer questions about a log file with nothing but the command line.

**The full task**

```text
First run:  python make_log.py
It creates app.log with 400 lines. Then answer these questions WITHOUT opening the file in an
editor and without Python. For each one, write down the command and the result.

1. How many lines does the file have?
2. What are the last 5 lines?
3. How many lines contain ERROR?
4. Which kinds of errors are there, and how often does each occur?
5. Which user caused the most errors?
6. Write all lines with TimeoutError to a new file timeouts.txt.

Then answer in your own words:
  a. What's the difference between > and >> ?
  b. Where does the shell look for a file if you only type its name?
```

**Hints**

- PowerShell: `Select-String "ERROR" app.log`, `Measure-Object -Line`, `Group-Object`. Bash: `grep`, `wc -l`, `sort | uniq -c`.
- Build long commands step by step. Look at the output after every `|`.

**Expected result**

- The file has 400 lines. The numbers of the kinds of errors from question 4 add up to the number from question 3.

---

## Exercise 2: Your first repository

**File:** [`ex2.md`](ex2.md) · **Sub-topics:** [2](../02_git_basics.md)

Create a repository for a small prompt collection and make five clean commits.

**The full task**

```text
Do this OUTSIDE this repo, in a new folder called prompt-lab.

1. Create the folder and start a repository in it.
2. Create .env with a made-up key. BEFORE the first git add, make sure that it can never be
   committed. Prove it with git status.
3. Commit 1: .gitignore and a README with one sentence.
4. Commit 2: prompts/answer.md with a first system prompt for a support assistant.
5. Commit 3: evals/questions.jsonl with 5 test questions and the expected facts.
6. Commit 4: improve the prompt. Look at git diff before you commit.
7. Change the prompt AND the README at the same time, and make two separate commits out of it.

Copy into this file: the output of git log --oneline, and the output of git show for commit 4.

Then answer with one command each:
  a. Which commits changed prompts/answer.md?
  b. What did the prompt look like in commit 2?
```

**Hints**

- `git add prompts/answer.md` adds only this one file.
- `git show ID:prompts/answer.md` shows a file as it was in a commit.

**Expected result**

- The history has six commits, each with a message that says what it does.
- `git log --all --oneline -- .env` shows nothing.

---

## Exercise 3: Break it and repair it

**File:** [`ex3.md`](ex3.md) · **Sub-topics:** [3](../03_undoing_changes.md)

Cause six accidents on purpose, and get out of each one.

**The full task**

```text
Use the prompt-lab repository from exercise 2. For each accident, write down the command that
helped, and why it was the right one.

1. You've changed the prompt and don't like it. You haven't added it yet.
2. You've added the README with git add, but it shouldn't be in the next commit.
3. The last commit has a spelling mistake in its message (not pushed).
4. You committed too early. You want the changes back in the folder, without the commit.
5. A commit from the middle of the history was a mistake. The later ones should stay.
6. You ran git reset --hard HEAD~2 and want the commits back.

At the end, make a table: accident, command, does it change the history (yes or no)?
```

**Hints**

- Look at the decision diagram at the beginning of the sub-topic.
- For number 6, `git reflog` is your friend.

**Expected result**

- After number 6, `git log --oneline` shows the same commits as before the accident.

---

## Exercise 4: A key in the history

**File:** [`ex4.py`](ex4.py) · **Sub-topics:** [3](../03_undoing_changes.md), [1](../01_command_line_basics.md)

Write a small program that searches text for things that look like keys, and use it before a commit.

**The full task**

```text
1. find_secrets(text) -> list[tuple[int, str]]
     Returns the line number and the name of the rule for each line that looks like a secret.
     Rules:
       - "aws key"      AKIA followed by 16 capital letters or digits
       - "llm key"      sk- followed by at least 20 letters, digits, _ or -
       - "password"     password = "..." or api_key = "..." with at least 8 characters
2. Ignore lines that contain "# allow-secret".
3. scan(folder) -> int
     Goes through all .py, .md, .env, .toml and .json files, prints
        settings.py:12  llm key
     and returns the number of places. NEVER print the secret itself.
4. The program ends with exit code 1 if it found something, and otherwise with 0.
5. Try it on the prompt-lab folder, with a made-up key.

Then answer in a comment: why isn't it enough to delete the key in a new commit?
And what are the first two things you do when a real key has been pushed?
```

**Hints**

- `re.compile(r"AKIA[0-9A-Z]{16}")`
- `Path(folder).rglob("*")` goes through all subfolders. Leave out `.git` and `.venv`.
- `sys.exit(1 if scan(...) else 0)`

**Expected result**

- For a file with one made-up key of each kind, you get three lines, and the exit code is 1.
- After you've removed the keys, the exit code is 0.

---

## Bonus: A check before every commit

**File:** [`bonus.md`](bonus.md) · **Sub-topics:** [2](../02_git_basics.md), [3](../03_undoing_changes.md), [1](../01_command_line_basics.md)

Let Git run your program from exercise 4 by itself.

**The full task**

```text
Git can run a program before each commit. This is called a hook. If the program ends with an
exit code other than 0, there's no commit.

1. Copy ex4.py into the prompt-lab repository as tools/find_secrets.py.
2. Create the file .git/hooks/pre-commit with this content:
       #!/bin/sh
       python tools/find_secrets.py .
3. Try to commit a file with a made-up key. The commit has to be refused.
4. Remove the key and commit again.
5. A colleague downloads your repository. Do they have the hook as well? Find out why (not).
6. Look at the tool "pre-commit" (pre-commit.com). What does it solve that your hook doesn't?

Write down your commands, the refused commit, and your answers to 5 and 6.
```

**Hints**

- On Linux and macOS, the file has to be executable: `chmod +x .git/hooks/pre-commit`.
- The `.git` folder isn't part of what gets pushed.

**Expected result**

- The commit with the key doesn't appear in `git log`.
