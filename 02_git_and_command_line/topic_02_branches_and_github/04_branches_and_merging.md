# 4: Branches and merging

**[Topic 2: Branches and GitHub](../README.md#topic-2-branches-and-github)** · **Sub-topic 4 of 8** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [3: Undoing changes safely](../topic_01_command_line_and_git_basics/03_undoing_changes.md) · **Next:** [5: Remotes and pull requests](05_remotes_and_pull_requests.md)

---

## Overview

A branch is a second line of work in the same project. You try something there, and the main line stays as it was. If it works, you bring both together. If it doesn't, you delete the branch.

**After this sub-topic you can**

- explain what a branch really is
- create, switch and delete branches
- merge a branch, and tell a fast-forward from a merge commit
- use one branch per experiment

**Why an AI Engineer needs it:** you want to compare a new chunk size, a different model and a rewritten prompt, and the running application must not notice anything. Each idea gets its own branch and its own measured result.

## 1. What a branch really is

It sounds like a copy of the project, but it isn't. A branch is only a **name that points to a commit**. Creating one takes no time and no space.

```mermaid
gitGraph
    commit id: "Add first prompt"
    commit id: "Ask for source"
    branch shorter-prompt
    commit id: "One sentence"
    checkout main
    commit id: "Log the tokens"
```

**How to read this diagram**

Each dot is a commit, and each line is a branch. Read it from left to right, so from old to new.

1. **The first two commits,** "Add first prompt" and "Ask for source", are on `main`.
2. **There, the branch `shorter-prompt` starts.** It begins with the same two commits and then gets one of its own, "One sentence".
3. **Meanwhile, `main` goes on** with "Log the tokens". The branch doesn't know anything about this commit, and `main` doesn't know "One sentence".

Both branches share the first two commits. After that, each goes its own way. When you make a commit, the name of the branch you're on moves along to the new commit. The other name stays where it is.

So a branch isn't a copy of all your files. It's only a name that points to one commit. That's why creating one takes less than a second, even in a large project.

`HEAD` tells Git which branch you're on. `git status` shows it in the first line, and VS Code shows it at the bottom left. Look at it before you commit. Commits on the wrong branch are the most common mistake with branches, and section 6 shows how to repair it.

## 2. Working with branches

```text
$ git switch -c shorter-prompt
Switched to a new branch 'shorter-prompt'
```

`-c` stands for create. Without it, you switch to a branch that already exists. When you switch, Git changes the files in your folder to the state of that branch. If you have a file open in VS Code, you'll see its content change.

| Task | Command |
|---|---|
| Show all branches | `git branch` |
| Create one and switch to it | `git switch -c name` |
| Switch | `git switch name` |
| Switch back to the previous one | `git switch -` |
| Delete one that's been merged | `git branch -d name` |

In older instructions, you'll find `git checkout -b name` and `git checkout name`. They do the same. `switch` was added later, because `checkout` had too many different meanings.

If you have changes that aren't committed, Git takes them with you when you switch. If they don't fit with the other branch, Git refuses. Then commit first, or use `git stash` ([3: Undoing changes safely](../topic_01_command_line_and_git_basics/03_undoing_changes.md)).

## 3. Merging: the simple case

You've made a commit on `shorter-prompt`, and nothing has happened on `main` in the meantime. To bring the work over, first switch to the branch that should **receive** it:

```text
$ git switch main
Switched to branch 'main'
$ git merge shorter-prompt
Updating 21fdd34..9bc5e29
Fast-forward
 prompts.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

**Fast-forward** means that Git only had to move the name `main` forward. Nothing needed to be combined, because `main` was simply a few commits behind.

Now the branch has done its job:

```text
$ git branch -d shorter-prompt
Deleted branch shorter-prompt (was 9bc5e29).
```

Only the name is deleted. The commits are part of `main` now. If the branch hadn't been merged yet, `-d` would refuse, and that protects you from losing work.

**Fast-forward: only the name moves.**

```text
before:   A --- B  main                 after:   A --- B --- C  main, shorter-prompt
                 \
                  C  shorter-prompt
```

**How to read this diagram**

The letters are commits, and the words next to them are the names of branches.

1. **Before:** `main` points to B. The branch `shorter-prompt` started there and is one commit further, at C.
2. **After:** both names point to C.

Look at what did **not** happen: no new commit was created. Nothing was changed on `main` since the branch started, so there was nothing to combine. Git only moved the name `main` one step forward. That's exactly what the word "fast-forward" means.

This also shows why you can delete the branch afterwards without worry. Only the name disappears. Commit C stays, because `main` points to it.

## 4. Merging: both sides have moved on

If there are new commits on `main` as well, Git has to combine two different states. It looks for the last commit that both have in common, and works out what each side has changed since then. If the changes are in different places, Git joins them and creates a **merge commit**. It has two parents:

```text
*   ec4f7f1 Merge branch 'german'
|\
| * 82f2d4c Answer in the language of the user
* | 1a29267 Admit when the answer is unknown
|/
* 9bc5e29 Limit answers to one sentence
```

This is the output of `git log --oneline --graph`. Read it from the bottom: after `9bc5e29`, the line splits in two, and at the top it comes together again.

If both sides have changed the **same line**, Git can't know which version you want. It stops and asks you. This is called a conflict, and it's neither dangerous nor a sign of a mistake. [6: Merge conflicts and rebase](06_conflicts_and_rebase.md) is about exactly that.

One thing Git can't see: two changes in different files may fit together as text and still not work together. You rename a function on one branch, and somebody uses the old name on the other. The merge goes through, and the program breaks. That's why the tests run again **after** every merge.

```mermaid
gitGraph
    commit id: "A"
    commit id: "B"
    branch shorter-prompt
    commit id: "C"
    checkout main
    commit id: "D"
    merge shorter-prompt id: "merge"
```

**How to read this diagram**

Compare this with the simple case above. Here, both lines have something of their own.

1. **A and B** are shared. `B` is the last commit that both have in common.
2. **On the branch,** C was added.
3. **On `main`,** D was added in the meantime, perhaps by a colleague.
4. **The merge** brings both together. Moving the name forward isn't enough any more, because then either C or D would be lost.

So Git creates a new commit. This merge commit at the end has two parents, `D` and `C`. To build it, Git compares both sides with `B` and takes over the changes of each.

If C and D changed different places, this works by itself. If they changed the same line, Git asks you. That's a conflict, and it's the subject of the next sub-topic.

## 5. How teams use branches

Most teams today work with one main branch that always works, and many small, short-lived branches:

```mermaid
flowchart LR
    M["main<br/>always works"] --> B["Branch for one task<br/>lives a few hours or days"]
    B --> P["Pull request<br/>tests, evals, review"]
    P --> M2["Back into main"]
    M2 --> D["Deployment"]
```

**How to read this diagram**

Follow a single task from left to right, for example "limit the answers to one sentence".

1. **`main` always works.** This is the version that users get, so nobody experiments there.
2. **You create a branch for this one task.** It lives for a few hours or days. The longer it lives, the more `main` moves away from it, and the harder it gets to bring them together.
3. **The pull request** is the checkpoint. The tests run, the evals measure whether the answers are still good, and a colleague reads the change.
4. **Back into `main`:** only when all of this is fine.
5. **Deployment:** the new version goes to the users.

In AI projects, a changed prompt goes through exactly the same steps as changed code, because it can break just as much.

This is called **trunk-based development** or GitHub flow. You'll also meet **Git flow**, with additional long-lived branches such as `develop` and `release`. It suits software that's delivered in fixed versions. For web services that are updated several times a week, it's usually more effort than it's worth.

The rule behind it is simple: **the longer a branch lives, the more painful the merge.** Somebody who works alone for three weeks and then merges, meets three weeks of changes by others. If a feature isn't finished yet, it can still go into `main`, switched off with a setting. This is called a feature flag ([Deployment and releases](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/05_deployment_strategies.md)).

A good name says what the branch is for: `fix/empty-question`, `feat/upload-pdf`, `exp/chunk-size-400`. `test2` and `asha-new` say nothing.

## 6. Committed on the wrong branch

You wanted to work on a branch, and forgot to switch. The commit is now on `main`, but not pushed yet:

| Step | Command | What it does |
|---|---|---|
| 1 | `git switch -c shorter-prompt` | Creates a branch here. It includes the commit |
| 2 | `git switch main` | Goes back to `main` |
| 3 | `git reset --hard HEAD~1` | Moves `main` back by one commit |

This works because a branch is only a name. In step 1, a second name is put on the same commit. In step 3, `main` moves back, and the commit stays reachable through the new name. Check with `git status` before step 3 that nothing uncommitted is lying around, because `--hard` would delete it.

```text
1. now             A --- B --- C  main

2. new name        A --- B --- C  main, my-feature

3. move main back  A --- B  main
                          \
                           C  my-feature
```

**How to read this diagram**

You wanted to work on a branch, but commit C landed on `main`. Three small steps repair this.

1. **Now:** `main` points to C, and there's no other name.
2. **Give C a second name:** `git branch my-feature`. Both names now point to C. This is the safety step, because from here on, C can't get lost.
3. **Move `main` back:** it points to B again, as if nothing had happened. C is still there, under the name `my-feature`.

You didn't move or copy any commit. Only the names were moved.

**Important:** do this only as long as you haven't pushed `main` yet. And keep the order. If you moved `main` back first, C would have no name, and you'd have to look for it with `git reflog`.

## How an AI Engineer uses this

You want to know which chunk size gives the best results in a RAG system. You could change the number in the code, run it, write down the result and change it back. After the fifth attempt, nobody knows which state belonged to which number. With branches, every experiment is a state that you can return to:

```shell
git switch main
git switch -c exp/chunk-400
```

Change `chunk_size` to 400 in `settings.toml`. Then run the test and save the result:

```shell
python run_evals.py > results/chunk-400.txt
git add settings.toml results/chunk-400.txt
git commit -m "Try chunk size 400: recall@5 0.86, 1.2 s per question"
```

You do the same with 800. Then you compare:

```shell
git diff exp/chunk-400 exp/chunk-800 -- settings.toml results/
```

The better one goes into `main`. You can keep the other branch or delete it, but note its result in the commit message or in a table in the README. A failed experiment that nobody knows about will be repeated.

If you compare many settings, a file with a list of settings and one program that runs them all is more practical than twenty branches. Branches are for changes to the **code**. For changes to numbers, use settings.

## Common mistakes

- Working on `main` directly in a team. One mistake there affects everyone.
- Merging in the wrong direction. The branch that should receive the changes has to be the current one.
- Letting a branch live for weeks. Merge `main` into it regularly, or make the task smaller.
- Putting several tasks on one branch. If one of them isn't good enough, the others have to wait.
- Not running the tests after a merge, because "there was no conflict".

## Interview questions with answers

**Question 1: What's a branch in Git, technically?**

**Answer:** A branch is a movable name for a commit. Because every commit knows its parent, this one commit leads to the whole history. When I commit, the name of the current branch moves to the new commit. That's why branches cost nothing, and why deleting one only removes the name.

**Why it matters:** With this picture, the behaviour of `merge`, `reset` and `rebase` can be derived instead of learned by heart.

**Real example:** After a commit on the wrong branch, two commands are enough to move it, because only names have to be moved.

**Follow-up:** What's a "detached HEAD"? **Answer:** You've switched to a commit directly instead of to a branch, for example to look at an old state. New commits don't belong to any branch there. If you want to keep them, create a branch with `git switch -c name`.

---

**Question 2: How would you organise branches for an AI product with five engineers?**

**Answer:** One `main` that can always be deployed. Every task gets a short branch, and it comes back through a pull request in which tests and a small evaluation run automatically. Changes to prompts take the same path as code. Unfinished features are behind a feature flag. Experiments get branches with the prefix `exp/`, and their results are recorded.

**Why it matters:** The question is about whether you know the cost of long-lived branches, and whether you treat prompts as seriously as code.

**Real example:** A team had one branch for "the new RAG version" for two months. The merge took a week. Afterwards, they put the new search behind a setting and merged every day.

**Follow-up:** What do you do when a branch can't be small? **Answer:** I split it into steps that each keep the application working: first a new interface with the old implementation behind it, then the new implementation next to the old one, then the switch, then the removal of the old one.

### More questions, short answers

1. **What's a fast-forward merge?** The target branch had no new commits, so only its name is moved forward.
2. **What's a merge commit?** A commit with two parents that brings two lines together.
3. **What does `git branch -d` protect you from?** From deleting a branch whose commits haven't been merged.
4. **Why short-lived branches?** Small differences are easy to review and rarely lead to conflicts.

## Quick revision

| Task | Command |
|---|---|
| New branch | `git switch -c name` |
| Switch | `git switch name` |
| Merge into the current branch | `git merge name` |
| Show the lines | `git log --oneline --graph --all` |
| Delete | `git branch -d name` |
| Compare two branches | `git diff main name` |

## Quick self-check

1. You're on `main` and run `git merge exp/chunk-400`. Which branch changes?
2. Why does creating a branch take no time, even in a huge project?
3. There was no conflict in the merge, but the program crashes. How's that possible?

<details>
<summary>Answers</summary>

1. `main`. The current branch receives the changes, and `exp/chunk-400` stays as it was.
2. Only a new name for an existing commit is created. No files are copied.
3. Git compares lines, not meaning. For example, one side renamed a function, and the other side still calls the old name in another file.

</details>

## Resources

- [Learn Git Branching](https://learngitbranching.js.org/): practise branches and merges as an interactive picture
- [Pro Git: Branching](https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell): what's behind it
- [Trunk-based development](https://trunkbaseddevelopment.com/): why short branches work

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Branches and GitHub.

**Previous:** [3: Undoing changes safely](../topic_01_command_line_and_git_basics/03_undoing_changes.md) · **Next:** [5: Remotes and pull requests](05_remotes_and_pull_requests.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2002_git_and_command_line/topic_02_branches_and_github/04_branches_and_merging.md)*
