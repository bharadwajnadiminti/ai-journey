# Exercises for Topic 2: Branches and GitHub

[All topics](../../README.md)

**Sub-topics:** [4: Branches and merging](../04_branches_and_merging.md) · [5: Remotes and pull requests](../05_remotes_and_pull_requests.md) · [6: Merge conflicts and rebase](../06_conflicts_and_rebase.md)

Write your answers directly in the files. Read the hints only after you've tried for ten minutes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | One branch per experiment | [4](../04_branches_and_merging.md) | [`ex1.md`](ex1.md) | to do |
| Exercise 2 | Solve a conflict | [6](../06_conflicts_and_rebase.md) | [`ex2.md`](ex2.md) | to do |
| Exercise 3 | A pull request from start to finish | [5](../05_remotes_and_pull_requests.md) | [`ex3.md`](ex3.md) | to do |
| Exercise 4 | The rejected push | [5](../05_remotes_and_pull_requests.md), [6](../06_conflicts_and_rebase.md) | [`ex4.md`](ex4.md) | to do |
| Bonus | Contribute to somebody else's project | [5](../05_remotes_and_pull_requests.md), [4](../04_branches_and_merging.md) | [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: One branch per experiment

**File:** [`ex1.md`](ex1.md) · **Sub-topics:** [4](../04_branches_and_merging.md)

Compare two versions of a prompt on two branches, and merge the better one.

**The full task**

```text
Use the prompt-lab repository from Topic 1.

1. Create the branch exp/short-answers. Change the prompt so that answers have one sentence.
2. Go back to main and create exp/step-by-step. Change the prompt so that answers contain
   numbered steps.
3. For each branch, write the file results.md with 5 questions and the answers you'd expect
   (or real answers from a model you have access to), and give each answer 0 or 1 point.
4. Compare the two branches with git diff.
5. Merge the better one into main. Which kind of merge was it, and why?
6. Make a small commit on main, and then merge the other branch as well. What's different now?
7. Draw the history with git log --oneline --graph --all and copy it into this file.
8. Delete both branches.
```

**Hints**

- Before every `git switch -c`, check which branch you're on. A new branch starts from there.
- In step 6, you'll probably get a conflict. If you haven't read about conflicts yet, use `git merge --abort` and come back later.

**Expected result**

- Step 5 is a fast-forward, because main had no new commits.

---

## Exercise 2: Solve a conflict

**File:** [`ex2.md`](ex2.md) · **Sub-topics:** [6](../06_conflicts_and_rebase.md)

Create a conflict in a prompt on purpose, and solve it in such a way that both ideas survive.

**The full task**

```text
1. On main, prompts/answer.md contains the sentence:
      Answer in at most three sentences.
2. Branch a: change it to
      Answer in at most three sentences and name the document you used.
3. Branch b (from the same state of main): change it to
      Answer in the language of the question, in at most three sentences.
4. Merge a into main, then b. Copy the marks into this file and explain each part.
5. First go back with git merge --abort and check with git status that everything is clean.
6. Merge again and solve the conflict. The result must contain both ideas.
7. Check with git diff --check, then commit.
8. Do the same again with rebase instead of merge: reset main to the state before step 4 (with
   the ID from git reflog), merge a, and rebase b onto main.

Then answer: during the rebase, which version was under HEAD, and why?
```

**Hints**

- Write down the ID of the state before step 4. You'll need it in step 8.
- During a rebase, continue with `git rebase --continue`, not with `git commit`.

**Expected result**

- The final prompt demands the language of the question, at most three sentences and the name of the document.
- After the rebase, `git log --graph` shows a straight line.

---

## Exercise 3: A pull request from start to finish

**File:** [`ex3.md`](ex3.md) · **Sub-topics:** [5](../05_remotes_and_pull_requests.md)

Put the repository on GitHub and take a change through a pull request.

**The full task**

```text
1. Create a PRIVATE repository prompt-lab on GitHub and push your local one.
   Check first that no key and no private data is in the history.
2. In the settings, protect main: changes only through a pull request.
3. Create a branch, improve the prompt, add two test questions, commit and push.
4. Open a pull request. The description answers: what is different, why, and how do you know
   that it works? Include a small table with before and after.
5. Review your own change in the GitHub interface. Leave at least two comments on lines, one
   "blocking" and one "nit". Then fix the blocking one with a new commit.
6. Merge with "Squash and merge".
7. Update your local main and delete the branch in both places.

Copy the description of your pull request into this file.
```

**Hints**

- After `git push`, GitHub shows a link for opening the pull request.
- Because of the squash, you need `git branch -D` for the local branch.

**Expected result**

- `main` on GitHub has exactly one new commit, and a direct push to `main` is refused.

---

## Exercise 4: The rejected push

**File:** [`ex4.md`](ex4.md) · **Sub-topics:** [5](../05_remotes_and_pull_requests.md), [6](../06_conflicts_and_rebase.md)

Play two people who work on the same repository.

**The full task**

```text
1. Clone your prompt-lab repository a second time, into a folder called colleague.
   (For this exercise, turn off the protection of main, and turn it on again afterwards.)
2. In colleague: change the README, commit and push.
3. In your own folder: run git status BEFORE you fetch anything. What does it say, and is it right?
4. In your own folder: change prompts/answer.md, commit and try to push. Copy the message.
5. Look at what's new, without changing your files. Which two commands do you need?
6. Bring both together and push.
7. Repeat steps 2 to 6, this time with git pull --rebase. Compare the two histories.

Then answer: what would have happened with git push --force in step 4?
```

**Hints**

- `git fetch`, then `git log --oneline main..origin/main`.

**Expected result**

- Nobody's work is lost, and you can explain why `git status` was out of date in step 3.

---

## Bonus: Contribute to somebody else's project

**File:** [`bonus.md`](bonus.md) · **Sub-topics:** [5](../05_remotes_and_pull_requests.md), [4](../04_branches_and_merging.md)

Make a small, useful contribution to an open source project.

**The full task**

```text
1. Choose a Python library that you use. Read its CONTRIBUTING.md.
2. Look for something small and real: an example in the documentation that no longer works, a
   broken link, an unclear sentence. No artificial changes, they only cost the maintainers time.
3. Fork, clone, branch, change, run the checks of the project.
4. Open a pull request, with a friendly and short description.

Write down here: which project, what you changed, and what you learned from the reaction.
If you don't find anything useful at the moment, write down three candidates and come back later.
```

**Hints**

- Many projects mark good beginner tasks with the label "good first issue".

**Expected result**

- A pull request that somebody would be glad to receive, or three concrete candidates.
