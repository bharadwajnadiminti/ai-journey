# 5: Remotes and pull requests

**[Topic 2: Branches and GitHub](../README.md#topic-2-branches-and-github)** · **Sub-topic 5 of 8** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [4: Branches and merging](04_branches_and_merging.md) · **Next:** [6: Merge conflicts and rebase](06_conflicts_and_rebase.md)

---

## Overview

Until now, everything happened on your own computer. GitHub holds a second copy of the repository, so that others can work with it, tests can run automatically, and your work survives a broken laptop.

A **pull request** is the way in which a branch gets into `main` in a team: you ask for it, the tests run, somebody reads the change, and then it's merged.

**After this sub-topic you can**

- download a repository, and exchange commits with GitHub
- explain the difference between `fetch` and `pull`
- take a change through a pull request from start to finish
- write a description that helps the reviewer
- solve a rejected push

**Why an AI Engineer needs it:** nearly every company works this way. In AI teams, the results of the evaluation also appear in the pull request, so that everyone sees what a new prompt does before customers do.

## 1. Two repositories that know each other

Your computer and GitHub each have a complete repository with the whole history. They don't synchronise by themselves. You decide when commits go back and forth.

```mermaid
flowchart LR
    subgraph Computer["Your computer"]
        W["Working folder"]
        L["main"]
        O["origin/main<br/>what GitHub had<br/>the last time you looked"]
    end
    subgraph GH["GitHub"]
        R["main"]
    end
    R -->|"git fetch"| O
    O -->|"git merge"| L
    L -->|"git push"| R
```

**How to read this diagram**

On the left is your computer with three things, and on the right is GitHub. Notice that `main` exists **twice**, and that there's also `origin/main`.

1. **`main` on GitHub** is what everybody shares.
2. **`origin/main` on your computer** is a note: this is how `main` looked on GitHub the last time you asked.
3. **`main` on your computer** is where you work.

Now the arrows:

- **`git fetch`** only updates the note. Your own files aren't touched.
- **`git merge`** brings what's in the note into your own `main`.
- **`git push`** sends your commits to GitHub.

There's no direct line from GitHub to your `main`. Everything comes in two steps. That gives you the chance to look at what the others have done before you take it over.

`origin` is the usual name for the copy on GitHub. `origin/main` is a kind of note on your computer: "this is where `main` was on GitHub when I last asked". It gets out of date as soon as somebody else pushes. Many surprises come from forgetting this.

## 2. Downloading and connecting

If the project already exists on GitHub, download it once:

```shell
git clone https://github.com/user/support-bot.git
cd support-bot
```

If you've started on your computer, create an empty repository on GitHub and connect the two:

```shell
git remote add origin https://github.com/user/support-bot.git
git push -u origin main
```

`-u` remembers which branch belongs to which. After that, `git push` alone is enough.

When you push for the first time, Git asks for a login. On Windows, a browser window opens, and you log in to GitHub there. On a server, you use an SSH key or a token with limited rights. Your GitHub password doesn't work in the terminal.

## 3. fetch, pull and push

| Command | What happens |
|---|---|
| `git fetch` | Gets new commits from GitHub and updates `origin/main`. Your files stay as they are |
| `git pull` | `fetch`, and then merges the new commits into your current branch |
| `git push` | Sends your commits to GitHub |

`fetch` is always harmless. If you'd like to see what's coming before you take it over, do it in two steps:

```shell
git fetch
git log --oneline main..origin/main
git pull
```

The second line shows the commits that GitHub has and you don't.

**The push is rejected.** Sooner or later you'll see this:

```text
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to 'https://github.com/user/support-bot.git'
```

It means that there are commits on GitHub that you don't have. If Git accepted your push now, they'd be overwritten. So get them first with `git pull`, solve a conflict if there is one, run the tests, and push again. Never answer this message with `git push --force`, because that would delete the work of your colleague from the branch.

```mermaid
flowchart LR
    G["GitHub"] -->|"git fetch"| O["origin/main<br/>on your computer"]
    O -->|"git merge"| M["your branch<br/>and your files"]
    G -->|"git pull = both steps"| M
    M -->|"git push"| G
```

**How to read this diagram**

Here are the four commands in one picture. GitHub is on the left, and your branch is on the right.

1. **`git fetch`, upper way, first part:** it gets the news and puts it into `origin/main`. Nothing changes in your files.
2. **`git merge`, upper way, second part:** it brings it into your branch.
3. **`git pull`** does both of these steps at once. That's why it can lead to a conflict: the merge is contained in it.
4. **`git push`** goes in the other direction and sends your commits.

Use `git pull` when you just want to be up to date. Use `git fetch` when you first want to see what's coming, for example with `git log main..origin/main`.

**A good habit:** pull in the morning before you start. Then your branch begins at the newest state.

## 4. A pull request from start to finish

```mermaid
sequenceDiagram
    participant Y as You
    participant G as GitHub
    participant C as Automatic checks
    participant R as Reviewer
    Y->>G: push the branch
    Y->>G: open a pull request
    G->>C: run tests and evals
    C-->>G: result
    G->>R: please review
    R-->>Y: comments
    Y->>G: push corrections
    R-->>G: approve
    G->>G: merge into main
```

**How to read this diagram**

Time runs from top to bottom. There are four participants: you, GitHub, the automatic checks and a reviewer.

1. **You push your branch and open the pull request.** With this you're saying: please look at this change before it goes into `main`.
2. **GitHub starts the checks by itself.** The tests and evals run on a server. The dotted arrow brings back the result, green or red.
3. **GitHub informs the reviewer.** They read the change and write comments.
4. **You push corrections** to the same branch. The pull request updates itself, and you don't need a new one.
5. **The reviewer approves it,** and GitHub merges it into `main`.

Steps 3 and 4 often repeat a few times. That's normal, even among experienced people, and it isn't a judgement about you.

**Step 1: a branch and a commit**

```shell
git switch main
git pull
git switch -c fix/unknown-answers
```

Now change the prompt and run the tests. Then save it and send it to GitHub:

```shell
git add prompts/answer.md evals/questions.jsonl
git commit -m "Admit when the documents don't contain the answer"
git push -u origin fix/unknown-answers
```

**Step 2: open the pull request.** GitHub prints a link after the push. The description should answer three questions: what is different, why, and how do you know that it works? For a change to a prompt, it could look like this:

```text
Admit when the documents don't contain the answer

Why: in 7 of 40 test questions, the assistant invented an answer although
the search had found nothing (see the examples in evals/failures.md).

What: one new rule in the prompt, and 10 new test questions without an answer
in the documents.

Result on 50 questions:
                         before    after
  right answers            82%      81%
  invented answers         14%       2%
  tokens per answer        640      655

Open question: the answer "I don't know" sounds rather short. Suggestions welcome.
```

A reviewer can decide with this. "Improved the prompt" would force them to find out everything themselves, or to agree without looking.

**Step 3: respond to comments.** Make the corrections on the same branch, commit and push. The pull request updates itself. Answer every comment, even if it's only with "done" or with a reason why you'd rather leave it.

**Step 4: merge.** GitHub offers three ways:

| Way | What's in `main` afterwards | When |
|---|---|---|
| Merge commit | All commits, plus one merge commit | You want to keep the single steps |
| Squash and merge | One commit with everything | Many small in-between commits; very common |
| Rebase and merge | All commits in a row, without a merge commit | The team wants a straight history |

**Step 5: clean up.**

```shell
git switch main
git pull
git branch -d fix/unknown-answers
```

After "squash and merge", Git says that the branch isn't fully merged, because `main` contains a new commit instead of yours. If the pull request really is merged, you can delete the branch with `-D`.

## 5. Protecting main

In the settings of a repository, you can define rules for `main`: no direct push, only through a pull request, at least one approval, and all checks green. This also protects you from yourself. Turn it on for your own projects too, at least "no force push". It costs nothing, and visitors to your profile can see that you work properly.

Automatic checks are the subject of [CI with GitHub Actions](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/04_github_actions.md).

## 6. Fork: contributing to other projects

You can't push to a project that isn't yours. So you create your own copy on GitHub, a **fork**, push your branch there, and open a pull request to the original. A correction in the documentation of a library you use is a good first contribution. Read the file `CONTRIBUTING.md` of the project first. It explains what the maintainers expect.

```mermaid
flowchart LR
    U["original project"] -->|"1. fork"| F["your copy on GitHub"]
    F -->|"2. clone"| L["your computer"]
    L -->|"3. push a branch"| F
    F -->|"4. pull request"| U
```

**How to read this diagram**

You want to correct a mistake in a library that belongs to somebody else. You aren't allowed to write to it, so you take a detour. Follow the numbers.

1. **Fork:** GitHub creates a copy of the project in your account. You're allowed to do anything in it.
2. **Clone:** you get this copy onto your computer.
3. **Push:** you make a branch, correct the mistake and send the branch to **your** copy.
4. **Pull request:** you ask the original project to take over your change. The owners read it and decide.

The original is only changed in step 4, and only if the owners agree. So you can't break anything.

At work, you'll rarely need a fork, because your team has write access to its own repositories. There, steps 2, 3 and 4 are enough.

## How an AI Engineer uses this

A colleague opens a pull request with the title "Use the new embedding model". Two files have changed, and the tests are green. You ask three questions in the review:

1. Were all documents embedded again? Vectors from two different models can't be compared with each other.
2. What does the search evaluation say, before and after?
3. What happens during the change? For how long are both indexes needed?

The first question prevents a serious failure. The tests only checked that the code runs. They didn't notice that half of the index would still have been from the old model. This is what reviews are for: checking what automatic tests can't see.

## Common mistakes

- Starting a branch from an old `main`. Always run `git switch main` and `git pull` first.
- Pull requests with 60 changed files. Nobody reads them carefully. Up to about 300 changed lines are a good size.
- `git push --force` on a shared branch.
- An empty description, or one that repeats what the code shows, without the reason.
- Taking comments personally. The comment is about the code. Ask if you don't understand something.
- Merging your own pull request without waiting for the checks.

## Interview questions with answers

**Question 1: What's the difference between `git fetch` and `git pull`?**

**Answer:** `fetch` gets the new commits and updates my note about GitHub, `origin/main`, without touching my branch or my files. `pull` does the same and then merges the commits into my current branch. If I want to look before I take something over, I use `fetch`.

**Why it matters:** Whoever knows the difference can explain why `git status` says "up to date" although a colleague has just pushed. The note was old.

**Real example:** Before a release, I run `git fetch` and `git log main..origin/main` to see what else would go live.

**Follow-up:** What does `git pull --rebase` do? **Answer:** It puts my own commits on top of the new ones instead of creating a merge commit. Many teams use it as the default because the history stays easy to read.

---

**Question 2: What do you look at when you review a change to an LLM application?**

**Answer:** First the description: which problem is solved? Then the numbers: are there results before and after, on enough cases, and has the cost or the waiting time changed? Then the code: what happens with an empty answer, a timeout, or an answer in the wrong format? And finally security: can text from a user or a document trigger an action, and does anything private end up in the logs?

**Why it matters:** A change to a prompt looks harmless, because only a few words are different. Without numbers, a review of it is only a matter of taste.

**Real example:** A shorter prompt saved 30 percent of the tokens. The review asked for the evaluation, and it turned out that the sources were missing in every fifth answer.

**Follow-up:** What if there's no evaluation yet? **Answer:** Then I ask for ten to twenty cases with the outputs before and after, side by side. That's half an hour of work, and it's the beginning of an evaluation set.

### More questions, short answers

1. **What's `origin`?** The usual name of the copy on GitHub.
2. **Why is a push rejected?** There are commits on GitHub that you don't have locally.
3. **What does "squash and merge" do?** It turns all commits of the branch into a single one on `main`.
4. **What's a fork?** Your own copy of somebody else's repository on GitHub.

## Quick revision

| Task | Command |
|---|---|
| Download a project | `git clone URL` |
| Get news without changing anything | `git fetch` |
| Get and merge | `git pull` |
| Send a new branch | `git push -u origin name` |
| What does GitHub have that I don't? | `git log main..origin/main` |
| After the merge | `git switch main`, `git pull`, `git branch -d name` |

## Quick self-check

1. `git status` says "Your branch is up to date", but your colleague pushed five minutes ago. Is Git lying?
2. Your push is rejected. What are the next three steps?
3. Which three questions should a description of a pull request answer?

<details>
<summary>Answers</summary>

1. No. It compares with its last note about GitHub. After `git fetch`, it shows the new commits.
2. `git pull`, run the tests (and solve a conflict if there is one), `git push`.
3. What's different, why, and how do you know that it works?

</details>

## Resources

- [GitHub: about pull requests](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/proposing-changes-to-your-work-with-pull-requests/about-pull-requests): all functions
- [GitHub Skills](https://skills.github.com/): short courses that take place in a real repository
- [Google: code review guide](https://google.github.io/eng-practices/review/): what to look at, and in what tone

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Branches and GitHub.

**Previous:** [4: Branches and merging](04_branches_and_merging.md) · **Next:** [6: Merge conflicts and rebase](06_conflicts_and_rebase.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2002_git_and_command_line/topic_02_branches_and_github/05_remotes_and_pull_requests.md)*
