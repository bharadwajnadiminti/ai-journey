# 3: Undoing changes safely

**[Topic 1: Command line and Git basics](../README.md#topic-1-command-line-and-git-basics)** · **Sub-topic 3 of 8** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [2: Git basics](02_git_basics.md) · **Next:** [4: Branches and merging](../topic_02_branches_and_github/04_branches_and_merging.md)

---

## Overview

Everyone breaks something sooner or later. With Git, that's rarely a problem, provided you know which command undoes what. This sub-topic goes through the typical accidents, from "I don't want this change after all" to "I've committed an API key".

**After this sub-topic you can**

- throw away changes that haven't been committed
- correct the last commit
- take back an older commit without rewriting the history
- find commits that seem to be lost
- act correctly when a key has ended up in Git

**Why an AI Engineer needs it:** you'll try out many prompts, settings and ideas that don't work. The faster and safer you can go back, the more you can try.

## 1. First decide where the change is

Which command is right depends only on where the change is now.

```mermaid
flowchart TD
    A["I want to undo something"] --> B{"Is it committed?"}
    B -->|"no, only edited"| C["git restore file"]
    B -->|"no, but added"| D["git restore --staged file"]
    B -->|"yes"| E{"Is it already<br/>on GitHub?"}
    E -->|"no"| F["git commit --amend<br/>or git reset"]
    E -->|"yes"| G["git revert"]
```

**How to read this diagram**

Before you type a command, answer the questions from top to bottom.

1. **Is it committed?** If you've only edited the file, `git restore file` brings back the last saved version. Be careful: your changes are then really gone.
2. **It's not committed, but you've already used `git add`:** `git restore --staged file` takes it out of the selection. The file itself stays as it is.
3. **It is committed. Is it already on GitHub?** This is the most important question.
4. **No:** only you have this commit. You may change it with `git commit --amend` or take it away with `git reset`.
5. **Yes:** others may have it already. Don't change it any more. `git revert` adds a new commit that takes it back.

**Remember:** what others have is never rewritten. You only add something.

The most important line is the one with GitHub. As long as a commit exists only on your computer, you may change it. As soon as others may have it, you don't change it any more. You add a new commit that takes it back.

## 2. Changes that aren't committed

**Throw away the changes in a file** and return to the state of the last commit:

```shell
git restore prompts.py
```

Careful: Git has never saved these changes, so they can't be brought back. Look at `git diff prompts.py` first.

**Take a file out of the staging area.** The change itself stays in the file:

```shell
git restore --staged prompts.py
```

**Get an old version of one file back**, without touching anything else:

```shell
git restore --source=HEAD~3 -- prompts.py
```

The file now looks as it did three commits ago. It counts as a normal change, which you can check and commit.

**Put something aside for a moment.** You're in the middle of a change and have to fix something urgent. `git stash` puts the unfinished work into a drawer and gives you a clean folder:

```text
$ git stash
Saved working directory and index state WIP on main: ec4f7f1 Merge branch 'german'
$ git stash list
stash@{0}: WIP on main: ec4f7f1 Merge branch 'german'
```

`git stash pop` gets it back. New files that Git doesn't know yet are only included with `git stash -u`. Don't leave anything in there for long, because after two weeks nobody knows what it was.

## 3. Correcting the last commit

You've committed and notice at once that a file is missing or that there's a typing mistake in the message:

```shell
git add evals/questions.jsonl
git commit --amend -m "Add prompt and its test questions"
```

`--amend` replaces the last commit with a new one. It gets a new ID. That's fine as long as you haven't pushed.

## 4. reset: moving back

`git reset` moves the current branch to an earlier commit. What happens to your files depends on the option:

| Command | The commits | The changes from them |
|---|---|---|
| `git reset --soft HEAD~1` | the last one is gone | are in the staging area |
| `git reset HEAD~1` | the last one is gone | are in the working folder |
| `git reset --hard HEAD~1` | the last one is gone | **are deleted** |

The soft version is useful when you've made three tiny commits and want to turn them into one good one:

```shell
git reset --soft HEAD~3
git commit -m "Limit answers to one sentence"
```

With `--hard`, you should stop for a moment. It also deletes changes that you've never committed, and those really are gone. Before a `--hard`, run `git status`. If anything is listed there that you may still need, use `git stash` first.

```text
                              the commit     staging area     your files
git reset --soft  HEAD~1        gone           kept             kept
git reset         HEAD~1        gone           emptied          kept
git reset --hard  HEAD~1        gone           emptied          thrown away

                         the further down, the more is thrown away
```

**How to read this diagram**

There are three versions of the same command. The three columns on the right show what happens to each of the three places from sub-topic [2: Git basics](02_git_basics.md). `HEAD~1` means "one commit back".

1. **`--soft`:** only the commit is gone. Your changes are still selected and still in your files. This is right if you only want to make the commit differently.
2. **Without an addition:** the selection is emptied as well. Your files keep the changes. This is right if you want to divide one large commit into several.
3. **`--hard`:** everything is thrown away, also in your files. Only use this if you're sure that you don't need the work any more.

The further down in the table, the more is lost. So start at the top, and go down a line only if it isn't enough.

## 5. revert: taking back something that others have

`git revert` creates a **new** commit that does the opposite of an old one. The history stays as it was, and everyone can see that something was taken back and why.

```mermaid
gitGraph
    commit id: "Add prompt"
    commit id: "Ask for source"
    commit id: "Always answer definitely"
    commit id: "Log the tokens"
    commit id: "Revert: Always answer definitely"
```

**How to read this diagram**

Each dot is a commit, and time runs from left to right.

1. **The third commit,** "Always answer definitely", was a mistake. Since then, the assistant invents answers.
2. **After that, somebody made another commit,** "Log the tokens". That one is good and should stay.
3. **At the end is the revert.** It's a new commit that contains the exact opposite of the third one: the lines that were added are removed, and the ones that were removed come back.

The faulty commit is still there. Nothing was deleted, and everybody who already has it simply gets one more commit with their next `git pull`.

That's also good for later: in half a year, the history still shows that this was tried, and why it was taken back.

```shell
git log --oneline
git revert 1a29267
```

The first line shows you the ID of the bad commit, and the second one takes this commit back.

Notice that the commit doesn't have to be the last one. "Log the tokens" came later and stays. This is the big advantage of small commits: a bad change to a prompt can be taken out on its own. If the same commit had also contained the logging, both would be gone.

If a later commit has changed the same lines, Git can't decide on its own and reports a conflict. [6: Merge conflicts and rebase](../topic_02_branches_and_github/06_conflicts_and_rebase.md) shows how to solve it.

## 6. The safety net: reflog

Suppose you ran `git reset --hard HEAD~3` and realise that this was one commit too many. The commits no longer appear in `git log`. But Git keeps a diary of every place `HEAD` has been:

```text
$ git reflog
ec4f7f1 HEAD@{0}: commit (merge): Merge branch 'german'
1a29267 HEAD@{1}: commit: Admit when the answer is unknown
9bc5e29 HEAD@{2}: checkout: moving from german to main
82f2d4c HEAD@{3}: commit: Answer in the language of the user
```

Find the line from before the accident and make a branch at that place:

```shell
git branch rescue 1a29267
```

Your commits are back. The diary goes back about 90 days (30 for commits that nothing points to any more), and it exists only on your computer. It contains only what was committed at some point. That's one more reason to commit often: **what has been committed is almost never lost.**

## 7. A key has been committed

This happens to experienced people too. The order of the steps matters:

1. **Make the key invalid at once.** Go to the provider (OpenAI, Anthropic, AWS and so on), delete the key and create a new one. Do this first, before you touch Git. From the moment it was pushed, you have to assume that somebody has it, because programs search public repositories for keys all the time.
2. **Check the use.** Look in the dashboard of the provider for calls that aren't yours, and report them.
3. **Take the key out of the code** and read it from the environment. Put `.env` into `.gitignore`.
4. **Clean the history**, if necessary. `git filter-repo` can remove a text from all commits. Everybody who has the project then has to download it again. When the key is already invalid, this step is less urgent.

Deleting the line and making a new commit is **not** enough. The old commit still contains it:

```shell
git log -S "sk-test" --oneline
```

This finds every commit in which the text was added or removed.

It's better to prevent it. GitHub can refuse a push that contains a known type of key (**push protection**), and tools such as `gitleaks` check every commit on your own computer.

## How an AI Engineer uses this

You're trying to improve the prompt of an invoice reader. You've made four commits today:

```text
d4 Add three examples
c3 Ask the model to think step by step
b2 Rename the fields
a1 Log the raw answers
```

The evaluation shows that the result got better with `d4`, but the cost tripled with `c3`, and the quality didn't change. You don't throw away the day. You take back only this one commit:

```shell
git revert c3
python run_evals.py
```

The value stays the same, and the cost falls. In the commit message, you note the numbers: "Revert step by step reasoning: same accuracy (91%), three times the cost". Half a year later, somebody will suggest the same idea again, and will find the answer in the history.

## Common mistakes

- `git reset --hard` as the answer to every problem. In most cases, `git restore` or `git stash` is meant.
- Changing commits that are already on GitHub with `--amend` or `reset`, and then forcing the push. Your colleagues now have a different history from yours. On shared branches, use `revert`.
- Deleting the whole folder and downloading it again. This also deletes everything that you haven't pushed.
- Removing a leaked key only from the code, and not making it invalid.

## Interview questions with answers

**Question 1: What's the difference between `git reset` and `git revert`?**

**Answer:** `reset` moves the branch back to an earlier commit, so later commits disappear from the history. `revert` leaves the history alone and adds a new commit that undoes a chosen one. I use `reset` for commits that only I have, and `revert` for everything that's been pushed.

**Why it matters:** Whoever rewrites a shared history creates problems for the whole team.

**Real example:** A new prompt went live and made the answers worse. With `git revert` and a new deployment, the old state was back in five minutes, and the history shows what happened.

**Follow-up:** Can you take back a revert? **Answer:** Yes. It's a normal commit, so you can revert it as well. That's useful when the change turns out to have been innocent.

---

**Question 2: Somebody has pushed an API key to a public repository. What do you do?**

**Answer:** First I make the key invalid and create a new one, because it has to be treated as known. Then I check in the dashboard whether it's been used. After that I take it out of the code, move it to a secret store or an environment variable, and clean the history if needed. At the end, I set up a check that prevents it next time, such as push protection.

**Why it matters:** The order shows whether you understand the risk. Many people start with cleaning up Git, while the key is being used by others.

**Real example:** Stolen cloud keys are often used to call expensive models or to start servers. The bill arrives at the end of the month.

**Follow-up:** Why isn't a private repository a reason to relax? **Answer:** It can become public later, and employees, contractors and connected tools can read it. A key in there is known to far more people than needed.

### More questions, short answers

1. **What does `git commit --amend` do?** It replaces the last commit with a corrected one that has a new ID.
2. **Which kind of reset deletes your work?** `--hard`, also changes that were never committed.
3. **Where do you find commits that seem to be lost?** In `git reflog`.
4. **What does `git stash` do?** It puts changes that aren't committed aside, and `git stash pop` brings them back.

## Quick revision

| Situation | Command |
|---|---|
| Throw away an edit | `git restore file` |
| Take out of the staging area | `git restore --staged file` |
| Old version of one file | `git restore --source=ID -- file` |
| Correct the last commit (not pushed) | `git commit --amend` |
| Undo the last commit, keep the changes | `git reset --soft HEAD~1` |
| Take back a commit that's been pushed | `git revert ID` |
| Find lost commits | `git reflog` |
| Put work aside | `git stash`, `git stash pop` |

```mermaid
flowchart TB
    A{"What do you want to undo?"} -->|"a change in a file"| B["git restore"]
    A -->|"something in the staging area"| C["git restore --staged"]
    A -->|"the last commit,<br/>not pushed"| D["git commit --amend<br/>or git reset"]
    A -->|"a commit that others have"| E["git revert"]
    A -->|"I've lost a commit"| F["git reflog"]
```

**How to read this diagram**

This is a summary for looking things up. Begin with the question at the top and choose the sentence that fits your situation.

1. **A change in a file that isn't saved in Git:** `git restore`.
2. **Something is in the staging area by mistake:** `git restore --staged`.
3. **The last commit was wrong, and you haven't pushed it:** `git commit --amend` for small corrections, or `git reset`.
4. **Others already have the commit:** `git revert`.
5. **You've lost a commit,** for example after a `reset --hard`: `git reflog` shows where you were before.

The last point is the comforting one: what was committed once can nearly always be found again for some weeks. What was never committed can't. So commit often, also things that are half finished, on your own branch.

## Quick self-check

1. The last commit is already on GitHub and is wrong. `reset` or `revert`?
2. After `git reset --hard HEAD~1`, you want the commit back. How?
3. Why isn't it enough to delete a committed key in a new commit?

<details>
<summary>Answers</summary>

1. `git revert`, because others may already have the commit.
2. Look up its ID in `git reflog`, then `git branch rescue ID` or `git reset --hard ID`.
3. The old commit still contains it, and everyone with access can read it. The key has to be made invalid.

</details>

## Resources

- [Oh Shit, Git!?!](https://ohshitgit.com/): the way out of typical accidents, short and honest
- [Pro Git: Undoing Things](https://git-scm.com/book/en/v2/Git-Basics-Undoing-Things): the same in more detail
- [GitHub: removing sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository): cleaning the history

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Command line and Git basics.

**Previous:** [2: Git basics](02_git_basics.md) · **Next:** [4: Branches and merging](../topic_02_branches_and_github/04_branches_and_merging.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2002_git_and_command_line/topic_01_command_line_and_git_basics/03_undoing_changes.md)*
