# 6: Merge conflicts and rebase

**[Topic 2: Branches and GitHub](../README.md#topic-2-branches-and-github)** · **Sub-topic 6 of 8** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [5: Remotes and pull requests](05_remotes_and_pull_requests.md) · **Next:** [7: Good commits and code review](../topic_03_working_like_a_team/07_commits_and_code_review.md)

---

## Overview

A conflict appears when two people have changed the same lines and Git can't decide which version is right. It asks you. That's all. This sub-topic shows how to read and solve a conflict calmly, and introduces **rebase**, a second way of bringing branches together.

**After this sub-topic you can**

- read the marks that Git writes into a file
- solve a conflict, and check that the result makes sense
- explain the difference between merge and rebase
- tidy up your own commits before others see them
- say when you must not rebase

**Why an AI Engineer needs it:** prompts are often long texts in a single file, and several people improve them at the same time. That's the perfect place for conflicts. And whoever solves such a conflict carelessly ends up with two contradictory instructions in the prompt, without any error message.

## 1. How a conflict arises

Two people start from the same line in `prompts.py`:

```text
before    PROMPT = "Answer in one sentence and name the source."

Asha      PROMPT = "Answer in one sentence and name the source. If unsure, say so."
Ben       PROMPT = "Answer in one sentence, in the language of the user, and name the source."
```

Both changes are good. But they affect the same line. If Git took one of them, the other would be lost. So it stops:

```text
$ git merge german
Auto-merging prompts.py
CONFLICT (content): Merge conflict in prompts.py
Automatic merge failed; fix conflicts and then commit the result.
```

Nothing is broken. The project is in an intermediate state, and there are two ways out: solve the conflict, or go back with `git merge --abort`. The second one brings you exactly to where you were before. Remember it, because it takes away the fear.

## 2. Reading the marks

Git has written both versions into the file:

```text
<<<<<<< HEAD
PROMPT = "Answer in one sentence and name the source. If unsure, say so."
=======
PROMPT = "Answer in one sentence, in the language of the user, and name the source."
>>>>>>> german
```

- Between `<<<<<<<` and `=======` is the version of the branch you're **on**.
- Between `=======` and `>>>>>>>` is the version that's **coming in**, here from the branch `german`.

VS Code colours these places and offers buttons: **Accept Current**, **Accept Incoming** and **Accept Both**. The buttons are quick, but they don't think. "Accept Both" would leave two lines that both start with `PROMPT =`. Python would run without an error, the second line would win, and the first one would silently have no effect.

## 3. Solving it

```mermaid
flowchart TD
    A["Conflict"] --> B["Understand both changes<br/>What did each side want?"]
    B --> C["Write the version that<br/>does justice to both"]
    C --> D["Delete all marks"]
    D --> E["Run tests and evals"]
    E --> F["git add file<br/>git commit"]
    A -.->|"not now"| G["git merge --abort"]
```

**How to read this diagram**

Read it from top to bottom. You're in the middle of a merge, and Git has stopped.

1. **Understand both changes.** What did each side want? If you don't know, ask the person who made the other one. That's the most important step, and it's skipped most often.
2. **Write the version that does justice to both.** It's often neither the upper nor the lower one, but a third.
3. **Delete all marks:** `<<<<<<<`, `=======` and `>>>>>>>`. If one stays in, it's a syntax error in code, and in a prompt file nobody notices it.
4. **Run the tests and evals.** Two good changes can be bad together.
5. **`git add` and `git commit`** finish the merge.

The dotted arrow is your emergency exit. With `git merge --abort`, you're back where you were before, and you can start again in peace.

The right result here contains both wishes:

```python
PROMPT = "Answer in one sentence, in the language of the user, and name the source. If unsure, say so."
```

Then:

```text
$ git add prompts.py
$ git commit -m "Merge branch 'german'"
[main ec4f7f1] Merge branch 'german'
```

`git add` means "I've solved this file". If several files are affected, `git status` lists those that are still open under **Unmerged paths**.

Two checks before the commit save you a lot of trouble:

1. Search the whole project for marks you've forgotten: `git diff --check` reports them.
2. Run the tests. The version you've just written never existed before, so nobody has tested it.

If you don't understand the other change, don't guess. Look at the commit (`git log --merge -p` shows the commits that are involved) or ask the person who wrote it. That takes two minutes, and it's much cheaper than losing somebody's work.

## 4. Rebase: the same goal by another way

Your branch and `main` have moved apart:

```text
* 3379f37 Log the scores
* 2266a12 Add reranker
| * 528873e Fix empty question        (main)
|/
* 221c8e6 Add first prompt
```

**How to read this diagram**

Read this output from `git log` from the bottom upwards.

1. **At the bottom, `221c8e6`:** the last commit that both sides share.
2. **There, the line splits.** On the right, `main` continues with `528873e Fix empty question`.
3. **On the left is your branch** with two commits: "Add reranker" and "Log the scores".

So `main` has something that you don't have, and you have something that `main` doesn't have. There are two ways of bringing this together.

A **merge** would create a commit with two parents. A **rebase** does something else. It lifts up your commits and puts them on top of the newest state of `main`, as if you'd only started now:

```shell
git switch exp
git rebase main
```

```text
* 525990b Log the scores
* 8609c94 Add reranker
* 528873e Fix empty question        (main)
* 221c8e6 Add first prompt
```

The history is a straight line now, and easier to read. But look at the IDs. "Add reranker" was `2266a12` and is now `8609c94`. Git has written **new commits** with the same content. The old ones are no longer part of the branch.

This leads to the most important rule about rebase: **never rebase commits that others are already working with.** They have the old commits, you have the new ones, and Git thinks they're different things. On your own branch, on the other hand, rebasing is perfectly normal.

If your own branch is already on GitHub, the next push is rejected after a rebase, because the history has changed. Then use:

```shell
git push --force-with-lease
```

This overwrites the branch on GitHub, but only if nobody else has pushed there in the meantime. The plain `--force` doesn't check that.

**Merge and rebase next to each other:**

```text
start             A --- B --- D          main
                         \
                          C1 --- C2      your branch

merge             A --- B --- D --- M    M has two parents, nothing else changes
                         \         /
                          C1 --- C2

rebase            A --- B --- D --- C1' --- C2'    a straight line, but C1' and C2' are new commits
```

**How to read this diagram**

At the top is the start: `main` has moved on to D, and your branch has the commits C1 and C2. Below it are the two results.

1. **Merge:** all commits stay exactly as they are. A new one, M, is added, and it has two parents. You can still see later that there were two lines.
2. **Rebase:** your two commits are lifted up and put on top of D. The result is a straight line. But notice the marks: C1' and C2' aren't C1 and C2. They have the same changes, but different IDs, because their predecessor is a different one.

From this follows the most important rule: use rebase only for commits that nobody else has. If a colleague is working with the old C1 and you replace it with C1', the same change exists twice, and it gets confusing.

**In short:** merge keeps the history as it was, and rebase makes it easier to read.

## 5. Conflicts during a rebase

A rebase applies your commits one after the other, and can stop at each of them:

```text
CONFLICT (content): Merge conflict in prompts.py
error: could not apply b12a9a7... Shorten the prompt
```

Solve the conflict as in section 3, but continue differently:

| Goal | Command |
|---|---|
| I've solved it, go on | `git add prompts.py`, then `git rebase --continue` |
| Leave out this commit | `git rebase --skip` |
| Back to the state before the rebase | `git rebase --abort` |

One thing is confusing: during a rebase, the two sides are **swapped**. `HEAD` is now the state of `main`, and the incoming version is your own commit. That's because Git is standing on `main` and applying your work to it. So always read the content, and don't trust the word "current".

If you have to solve the same conflict again and again over ten commits, abort and do a merge instead. The result is the same, and you solve it only once.

## 6. Tidying up your own commits

Before you open a pull request, your branch often looks like this:

```text
Add reranker
fix typo
fix typo again
Log the scores
```

With `git rebase -i main` (`-i` for interactive), Git opens a list in which you can say what should happen to each commit:

```text
pick   2266a12 Add reranker
fixup  7c1d0aa fix typo
fixup  90bb312 fix typo again
pick   3379f37 Log the scores
```

`pick` keeps the commit, `fixup` merges it into the one above, `reword` lets you change the message, and `drop` deletes it. After you've saved the file, two clean commits remain. If your team uses "squash and merge", you can skip this, because GitHub does it for you.

## 7. Fetching a single commit

Sometimes you need only one commit from another branch, for example a correction that has to go into production today, while the rest of the branch isn't finished:

```shell
git switch main
git cherry-pick 528873e
```

Git creates a copy of this commit on the current branch. It gets a new ID. Use it for exceptions. If you need it every week, the branches live too long.

```text
experiment:   B --- X --- FIX --- Y          the branch isn't finished
                           |
                           | git cherry-pick
                           v
main:         B --- D --- FIX'               only the correction, with a new ID
```

**How to read this diagram**

At the top is a branch with an experiment, and at the bottom is `main`. There's one commit on the branch, FIX, that you need right now.

1. **The branch isn't finished.** X and Y are half-done, so you can't merge it.
2. **`git cherry-pick`** takes only the changes of FIX and applies them on `main`.
3. **On `main`, FIX' is created.** It has the same change but a new ID, because it has a different predecessor.

A typical case: while trying out a new search, you find a mistake that also affects the users of the current version. The correction must go out today, and the experiment stays where it is.

If you merge the branch later, Git usually notices that the change is already there. This only works well if FIX contains nothing but the correction. That's another reason for small commits.

## How an AI Engineer uses this

Two pull requests change the same prompt file. The first adds the rule "Answer in at most three sentences". The second adds "List every step the user has to take". Git reports a conflict because both rules were added at the same place, and a tired engineer clicks on "Accept Both".

The prompt now demands short answers **and** complete lists. The tests are green, because they only check whether an answer comes back. In production, some answers have three sentences and leave out steps, and others are twenty lines long. It takes a week until somebody finds the reason.

The team draws two conclusions. They split the big prompt into several small files, one per task, so that people get in each other's way less often. And they make it a rule that **after a conflict in a prompt, the evaluation has to run again**, because the combined text is a new prompt that nobody has measured.

## Common mistakes

- Leaving a mark such as `=======` in the file. In Python, that's a syntax error. In a prompt file, the model reads it, and nobody notices.
- Always choosing your own version, because you understand it better. This deletes the work of others.
- Rebasing `main` or another shared branch.
- Using `git push --force` instead of `--force-with-lease`.
- Panicking and downloading the project again. `--abort` brings you back at any time.

## Interview questions with answers

**Question 1: Merge or rebase: what's the difference, and what do you use when?**

**Answer:** Both bring two lines together. A merge creates a commit with two parents and leaves all existing commits as they are. A rebase writes my commits again on top of the other branch, so the history becomes a straight line, but the commits get new IDs. I rebase my own branch before the pull request, to bring it up to date and tidy it up. For shared branches, I only merge.

**Why it matters:** The difference decides whether you can accidentally cause trouble for the whole team.

**Real example:** Somebody rebased the shared branch `develop` and forced the push. For three colleagues, all commits appeared twice after the next pull.

**Follow-up:** How do you repair that? **Answer:** Somebody who still has the old state finds it in their `reflog` and creates a branch from it. This is pushed as the correct version. The others put their own commits on top of it. And after that, forced pushes to shared branches are blocked in the settings.

---

**Question 2: How do you solve a conflict that you don't understand?**

**Answer:** I look at the commits of both sides to find out what each wanted. If that's not enough, I ask the author. Then I write a version that does justice to both and run the tests. If two people have made decisions that contradict each other, it isn't a Git problem. They have to talk to each other.

**Why it matters:** Conflicts are often a sign that two people are working on the same thing without knowing.

**Real example:** One branch raised the timeout for the model to 60 seconds, and another lowered it to 10. No text could combine the two. The conversation revealed that one meant the chat, and the other the nightly job. Now there are two settings.

**Follow-up:** How do you get fewer conflicts? **Answer:** Small branches that are merged quickly, files that each have one task, automatic formatting with a tool such as Ruff so that nobody changes spaces by hand, and a short agreement about who is working on what.

### More questions, short answers

1. **What does `HEAD` mean in the marks of a conflict?** The version of the branch you're on. During a rebase, that's the branch you're rebasing onto.
2. **Why do commits have new IDs after a rebase?** The ID depends on the content and the parent. The parent has changed.
3. **What does `git cherry-pick` do?** It copies one single commit to the current branch.
4. **How do you get out of a merge you don't want any more?** `git merge --abort`.

## Quick revision

| Task | Command |
|---|---|
| Which files are open? | `git status` |
| Mark as solved | `git add file` |
| Finish the merge | `git commit` |
| Give up the merge | `git merge --abort` |
| Put my branch on the newest `main` | `git rebase main` |
| Continue the rebase | `git rebase --continue` |
| Give up the rebase | `git rebase --abort` |
| Push my own branch after a rebase | `git push --force-with-lease` |
| Search for forgotten marks | `git diff --check` |

## Quick self-check

1. In a conflict, what's between `<<<<<<<` and `=======`?
2. Why shouldn't you rebase `main`?
3. A conflict in a prompt has been solved, and all tests are green. What's still missing?

<details>
<summary>Answers</summary>

1. The version of the current branch (during a rebase: that of the target branch).
2. Others already have these commits. After the rebase, there would be new ones with other IDs, and the histories would no longer fit together.
3. The evaluation. The combined prompt is new, and tests of the code don't measure whether the answers are good.

</details>

## Resources

- [Pro Git: Rebasing](https://git-scm.com/book/en/v2/Git-Branching-Rebasing): with many drawings
- [GitHub: resolving a merge conflict](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/addressing-merge-conflicts/resolving-a-merge-conflict-using-the-command-line): step by step
- [VS Code: merge conflicts](https://code.visualstudio.com/docs/sourcecontrol/overview): the editor with three columns

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Branches and GitHub.

**Previous:** [5: Remotes and pull requests](05_remotes_and_pull_requests.md) · **Next:** [7: Good commits and code review](../topic_03_working_like_a_team/07_commits_and_code_review.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2002_git_and_command_line/topic_02_branches_and_github/06_conflicts_and_rebase.md)*
