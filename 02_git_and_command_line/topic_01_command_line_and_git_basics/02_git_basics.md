# 2: Git basics

**[Topic 1: Command line and Git basics](../README.md#topic-1-command-line-and-git-basics)** · **Sub-topic 2 of 8** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [1: Command line basics](01_command_line_basics.md) · **Next:** [3: Undoing changes safely](03_undoing_changes.md)

---

## Overview

Git saves the state of your project whenever you tell it to. Each saved state is called a **commit**. You can look at every old state, compare two of them, and go back.

You've had a repository on GitHub for a while. From this sub-topic on, you make the commits yourself.

**After this sub-topic you can**

- explain what a repository, a commit and the staging area are
- save your work with `status`, `add` and `commit`
- see what has changed, and when
- keep files such as `.env` out of Git
- describe why prompts and test data belong in Git too

**Why an AI Engineer needs it:** the behaviour of an LLM application changes with a single word in a prompt. When the answers were better last week, you need to know exactly what was different. With Git, that's one command. Without it, you're guessing.

## 1. The idea: three places

A file in a Git project passes through three places.

```mermaid
flowchart LR
    W["Working folder<br/>your files as you edit them"] -->|"git add"| S["Staging area<br/>what goes into the next commit"]
    S -->|"git commit"| R["Repository<br/>all commits, in the .git folder"]
    R -->|"git restore"| W
```

**How to read this diagram**

There are three places, and the commands on the arrows move your changes between them.

1. **Working folder:** here you edit your files as usual. Git sees the changes, but hasn't saved anything.
2. **`git add`** puts a change into the **staging area**. This is the selection for the next commit.
3. **`git commit`** takes exactly this selection and stores it permanently in the **repository**.
4. **`git restore`** goes backwards: it fetches the last saved version and throws away your current changes in the file.

Why is there a place in between? Suppose you've changed the prompt and also corrected a typing mistake in the README. With the staging area, you can make two separate commits out of this. If the new prompt turns out to be bad, you take back only that one, and the corrected README stays.

- The **working folder** holds the normal files that you open in VS Code.
- The **staging area** is a list of changes that you've chosen for the next commit.
- The **repository** is the collection of all commits. It lives in the hidden folder `.git` inside your project. If you delete `.git`, the files stay, but the whole history is gone.

Why the step in the middle? Because you often change several things at once. You correct a prompt and also fix a typing mistake in the README. With the staging area, you make two clean commits out of it instead of one mixed one.

## 2. Setting it up once

Install Git from [git-scm.com](https://git-scm.com/downloads), open a new terminal, and tell Git who you are. Every commit carries this name and address.

```shell
git config --global user.name "Asha Rao"
git config --global user.email "asha@example.com"
git config --global init.defaultBranch main
```

If your repository is public, everybody can read the email address in your commits. GitHub therefore gives you a second address that ends in `users.noreply.github.com`. You find it in the GitHub settings under **Emails**, and you can use it here.

## 3. The first commit

Say you're starting a small support assistant. The project has one file with a prompt.

```shell
mkdir support-bot
cd support-bot
git init
```

Create `prompts.py` with one line, `PROMPT = "Answer briefly."`, and a file `.env` with a key. Then ask Git what it sees:

```text
$ git status
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	.env
	prompts.py

nothing added to commit but untracked files present (use "git add" to track)
```

**Untracked** means that Git sees the file but doesn't look after it yet. And here's something important: `.env` is in the list. If you now wrote `git add .`, the key would go into Git. So first write a file called `.gitignore`:

```text
.env
.venv/
__pycache__/
```

Every line names something that Git should ignore. Now the commit:

```text
$ git add .
$ git commit -m "Add first prompt"
[main (root-commit) 61cca29] Add first prompt
 2 files changed, 2 insertions(+)
 create mode 100644 .gitignore
 create mode 100644 prompts.py
```

`git add .` puts all changes in the current folder into the staging area. `-m` stands for message. `61cca29` is the beginning of the **commit ID**. Git calculates this ID from the content, so it's different in your project, and no two commits have the same one.

## 4. Changing something and looking at the difference

You change the prompt so that the assistant names its source. Before you commit, look at what's different:

```text
$ git diff
diff --git a/prompts.py b/prompts.py
index 5ce9fe9..d4bfae7 100644
--- a/prompts.py
+++ b/prompts.py
@@ -1 +1 @@
-PROMPT = "Answer briefly."
+PROMPT = "Answer briefly and name the source."
```

Lines with `-` were there before, and lines with `+` are new. A changed line appears twice, first the old version and then the new one. `@@ -1 +1 @@` says where in the file this place is.

Make it a habit to read `git diff` before every commit. This is where you notice the `print` that you put in for debugging, or a key that you pasted in for a quick test.

```text
$ git commit -am "Ask for the source in the answer"
[main 21fdd34] Ask for the source in the answer
 1 file changed, 1 insertion(+), 1 deletion(-)
```

`-a` adds all files that Git already knows before committing. New files aren't included. You always have to add those yourself with `git add`.

One detail confuses many people: `git diff` shows only what is **not** in the staging area yet. After `git add`, it shows nothing any more, although nothing has been committed. To see what's going into the commit, use `git diff --staged`.

## 5. Reading the history

```text
$ git log --oneline
21fdd34 Ask for the source in the answer
61cca29 Add first prompt
```

The newest commit is at the top. To see a single one with its changes, use `git show 21fdd34`. These three variants answer most questions:

| Question | Command |
|---|---|
| Which commits changed the prompt? | `git log --oneline -- prompts.py` |
| When did the word "source" come into the project? | `git log -S "source" --oneline` |
| Who changed this line last, and in which commit? | `git blame prompts.py` |

`git blame` sounds like an accusation, but it's mainly used to find the commit whose message explains **why** a line looks the way it does.

A commit knows its **parent**, the commit before it. So the history is a chain, and `HEAD` is the name for the commit you're standing on right now. `HEAD~1` is the one before it, and `HEAD~3` is three steps back. You can use these names anywhere: `git diff HEAD~3 -- prompts.py` shows how the prompt has changed over the last three commits.

## 6. What belongs in Git, and what doesn't

| Into Git | Not into Git |
|---|---|
| Code, tests, README | `.env`, keys, passwords |
| Prompts, as normal files | `.venv`, because it can be built again |
| Small test and evaluation datasets | Large datasets and model files |
| `pyproject.toml` and `uv.lock` | Log files, caches, `__pycache__` |
| Settings without secrets | Personal data of customers |

Git keeps **every** version of every file for ever. A 500 MB model file that you commit and delete again an hour later stays in the history, and everybody who downloads the project waits for it. Such files belong in object storage such as Amazon S3, and Git only holds a small text file that says where they are and which version is used.

If a file is already in Git and you add it to `.gitignore` afterwards, nothing happens, because the list applies only to files that Git doesn't know yet. You have to take it out first. The file stays on your disk:

```shell
git rm --cached notes.log
git commit -m "Stop tracking the log file"
```

If the file contained a key, this isn't enough, because the key is still in the old commits. [3: Undoing changes safely](03_undoing_changes.md) explains what to do then.

## 7. The daily rhythm

```mermaid
flowchart TD
    A["Change something small"] --> B["git status<br/>which files?"]
    B --> C["git diff<br/>what exactly?"]
    C --> D["Run the tests"]
    D --> E["git add the files<br/>that belong together"]
    E --> F["git commit -m '...'"]
    F --> A
```

**How to read this diagram**

This is what you do several times a day. Start at the top and follow the circle.

1. **Change something small.** One thought, not five.
2. **`git status`:** which files have changed? You'll notice here if a file is included that shouldn't be, such as `.env`.
3. **`git diff`:** what exactly has changed? You'll often find a forgotten `print` here.
4. **Run the tests.**
5. **`git add`** only the files that belong together.
6. **`git commit`** with a message that says what it's about.
7. Then the next small change begins.

Steps 2 and 3 take half a minute, and they're skipped most often. They're what prevents a key from ending up on GitHub.

A good commit contains **one** thought. "Limit answers to one sentence" is one. "Various changes" is five, and in three weeks nobody will know which of the five made the answers worse. Several small commits a day are normal.

VS Code can do all of this too, in the **Source Control** view on the left. Clicking on a file shows the difference, the plus sign is `git add`, and the tick is `git commit`. Use whichever you like, but learn the commands first. Then you'll understand what the buttons do, and you can help yourself when VS Code only shows an error.

## How an AI Engineer uses this

A team writes its prompts in normal text files, next to the code:

```text
support-bot/
  prompts/
    answer.md          the system prompt
    summarise.md
  evals/
    questions.jsonl    40 questions with the expected facts
  src/
  .gitignore
```

On Tuesday, the share of right answers falls from 88 to 79 percent. An engineer asks Git what has changed in the prompts since Monday:

```shell
git log --oneline --since="2 days ago" -- prompts/
git diff HEAD~2 -- prompts/answer.md
```

The difference shows one new sentence: "Always give a definite answer." Somebody wanted the assistant to sound less hesitant. Now it also gives a definite answer when it finds nothing in the documents. The sentence is taken out, the 40 questions run again, and the value is back at 88 percent. The search took five minutes, because the prompt was in Git. If prompts are kept only in a web interface or in somebody's notes, this question can't be answered.

## Common mistakes

- Committing `.env`. Write `.gitignore` **before** the first `git add .`.
- Committing once a week with the message "update". Then going back means losing a week of work.
- Forgetting `git add` for a new file. The program works for you and fails for everybody else, because the file is missing. `git status` shows it as untracked.
- Putting outputs of the program into Git, such as logs or result files that change in every run.
- Running `git init` in your user folder by accident. Then Git sees all your private files. Delete the `.git` folder there and start again in the project folder.

## Interview questions with answers

**Question 1: What's the difference between the working folder, the staging area and the repository?**

**Answer:** The working folder holds the files I'm editing. The staging area holds the changes I've chosen for the next commit. The repository holds all commits so far. `git add` moves changes from the first to the second, and `git commit` from the second to the third.

**Why it matters:** Whoever knows the three places can explain almost every Git message. Whoever doesn't, memorises commands and is stuck as soon as something unexpected happens.

**Real example:** I changed a prompt and also cleaned up the logging. With `git add prompts/answer.md` I commit the prompt alone, so that its effect can be measured and undone on its own.

**Follow-up:** How do you choose only some of the changes within one file? **Answer:** With `git add -p`. Git shows each changed place and asks whether it should be included. VS Code offers the same with "Stage Selected Ranges".

---

**Question 2: How do you handle prompts, datasets and models in version control?**

**Answer:** Prompts are treated like code: as text files in Git, with small commits and a review. Small evaluation datasets go into Git too, so that a result can always be linked to the exact questions. Large datasets and model files go into object storage with a version, and Git holds the reference. In addition, I write the commit ID into the logs of the application, so that every answer can be traced back to the version of the prompt.

**Why it matters:** In LLM applications, a change to a text can do as much damage as a change to the code, but it doesn't cause an error message.

**Real example:** An evaluation report says "commit 21fdd34, 88 percent". Weeks later, the result can be repeated with exactly this state.

**Follow-up:** What if people without Git knowledge should be able to change prompts? **Answer:** Then a prompt tool with an interface makes sense, such as the prompt management in Langfuse. But it needs the same things: versions, a test before the release, and a way back.

### More questions, short answers

1. **What is `HEAD`?** The commit you're on at the moment.
2. **What does `.gitignore` do?** It names files that Git should not track. It has no effect on files that are already tracked.
3. **What is in a commit?** A snapshot of all files, the author, the time, the message, and the ID of the parent.
4. **How does `git diff` differ from `git diff --staged`?** The first shows changes that haven't been added, the second those that go into the next commit.

## Quick revision

| Task | Command |
|---|---|
| Start a repository | `git init` |
| What's going on? | `git status` |
| What has changed? | `git diff` |
| Choose changes | `git add file` |
| Save | `git commit -m "message"` |
| History | `git log --oneline` |
| One commit in detail | `git show ID` |
| Stop tracking a file | `git rm --cached file` |

## Quick self-check

1. You created `search.py` and ran `git commit -am "Add search"`. Why is the file not in the commit?
2. `git diff` shows nothing, but you've changed a file. What could be the reason?
3. Why does a big model file not belong in Git, even if you delete it later?

<details>
<summary>Answers</summary>

1. `-a` only includes files that Git already knows. A new file needs `git add search.py`.
2. The change is already in the staging area. `git diff --staged` shows it. Or the file is in `.gitignore`.
3. Git keeps every version in the history, so everyone downloads it for ever.

</details>

## Resources

- [Pro Git, chapters 1 and 2](https://git-scm.com/book/en/v2): the free standard book
- [gitignore templates](https://github.com/github/gitignore): ready-made lists, also for Python
- [Git reference](https://git-scm.com/docs): every command in detail

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Command line and Git basics.

**Previous:** [1: Command line basics](01_command_line_basics.md) · **Next:** [3: Undoing changes safely](03_undoing_changes.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2002_git_and_command_line/topic_01_command_line_and_git_basics/02_git_basics.md)*
