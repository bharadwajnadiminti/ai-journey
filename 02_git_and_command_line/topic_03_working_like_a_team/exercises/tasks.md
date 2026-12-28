# Exercises for Topic 3: Working like a team

[All topics](../../README.md)

**Sub-topics:** [7: Good commits and code review](../07_commits_and_code_review.md) · [8: Working with coding agents](../08_coding_agents.md)

Write your answers directly in the files. Read the hints only after you've tried for ten minutes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Better commit messages | [7](../07_commits_and_code_review.md) | [`ex1.md`](ex1.md) | to do |
| Exercise 2 | Review a change | [7](../07_commits_and_code_review.md) | [`ex2.md`](ex2.md), [`change.diff`](change.diff) | to do |
| Exercise 3 | Write a task for a coding agent | [8](../08_coding_agents.md) | [`ex3.md`](ex3.md) | to do |
| Exercise 4 | Rules for a project | [8](../08_coding_agents.md) | [`ex4.md`](ex4.md) | to do |
| Bonus | An agent under observation | [8](../08_coding_agents.md), [7](../07_commits_and_code_review.md) | [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Better commit messages

**File:** [`ex1.md`](ex1.md) · **Sub-topics:** [7](../07_commits_and_code_review.md)

Rewrite bad messages, and divide a mixed change.

**The full task**

```text
Part 1. Rewrite these messages. Invent a sensible reason where one is missing, and write a
body with the why for at least two of them.
  a. "update"
  b. "fixed bug in prompt"
  c. "changed temperature from 0.8 to 0.2"
  d. "add reranker, new readme, remove old tests"
  e. "asdf"

Part 2. You've changed all of this at once:
  - search.py: the filter by department was missing
  - search.py: all functions renamed to snake_case
  - README.md: installation described
  - prompts/answer.md: new rule about sources
  - pyproject.toml: httpx updated
Into how many commits do you divide it, in which order, and why in this order?

Part 3. Look at the last 10 commits of a real project (for example FastAPI). Which three
messages would help you in a year? What do they have that the others don't?
```

**Hints**

- Read the first line as the end of "If you apply this commit, it will ...".
- The most urgent correction should be able to go live alone.

**Expected result**

- Each first line has at most about 60 characters and contains a verb.
- In part 2, the missing filter is a commit of its own, because it's a security problem.

---

## Exercise 2: Review a change

**File:** [`ex2.md`](ex2.md), [`change.diff`](change.diff) · **Sub-topics:** [7](../07_commits_and_code_review.md)

Find the problems in a pull request, and write helpful comments.

**The full task**

```text
change.diff contains a change to an assistant. Its description says:
   "Faster answers with the small model. All tests are green."

1. Review it in the order from the notes: why, does it work, is it safe, is it understandable.
2. There are at least SIX problems of different importance. Find them.
3. Write a comment for each one, as you would on GitHub. Mark it as blocking, suggestion or nit.
4. Write down which information is missing in the description.
5. Decide: approve, or request changes? One sentence as a reason.
```

**Hints**

- Look at the changes in the tests first.
- What happens on the second call of `answer`? You know this trap from [Functions and arguments](../../../01_python_basics/topic_02_functions_and_modules/06_functions_and_arguments.md).

**Expected result**

- Among your blocking comments are the key in the code, the removed test and the missing results of an evaluation.

---

## Exercise 3: Write a task for a coding agent

**File:** [`ex3.md`](ex3.md) · **Sub-topics:** [8](../08_coding_agents.md)

Turn vague wishes into tasks whose result can be checked.

**The full task**

```text
Write a complete task for each of these wishes: goal with an example, place, limits, check,
and whether you want a plan first.

  a. "The program should be able to read PDFs too."      (project: ask-docs from Python)
  b. "Sometimes the answers are empty."
  c. "Tidy up the code a bit."

Then:
  1. Swap roles. Read your own task as if you knew nothing about the project. Which question
     would you ask first? Add the answer to the task.
  2. One of the three wishes can't be turned into a good task until you know more. Which one?
     What do you have to find out first, and how?
```

**Hints**

- For b, you first need an example. A task without a known cause is an investigation, and that can be a task too: "Find out why, and don't change anything."

**Expected result**

- Each task contains a command that shows whether it's finished.

---

## Exercise 4: Rules for a project

**File:** [`ex4.md`](ex4.md) · **Sub-topics:** [8](../08_coding_agents.md)

Write an AGENTS.md for one of your own projects.

**The full task**

```text
1. Write an AGENTS.md of at most 40 lines for a project of yours (for example prompt-lab or
   ask-docs): purpose, commands, structure, rules, what must be done before finishing.
2. For each rule, write in a second list why it's there. If you don't find a reason, delete the
   rule.
3. Mark the rules that a tool could check. Move at least one of them to a tool (Ruff, pytest, or
   the hook from Topic 1).
4. Ask somebody (or imagine a new colleague): can they start the project with this file alone?
```

**Hints**

- Don't write down what can be seen from the code. Write down what somebody would do wrong.

**Expected result**

- A file that's useful to a person and to an agent, without empty phrases such as "write clean code".

---

## Bonus: An agent under observation

**File:** [`bonus.md`](bonus.md) · **Sub-topics:** [8](../08_coding_agents.md), [7](../07_commits_and_code_review.md)

Let a coding agent solve a small task, and review its work like that of a stranger.

**The full task**

```text
Choose a task that you've ALREADY solved yourself, for example an exercise from Python basics.

1. Write the task as in exercise 3, without showing your solution.
2. Start from a clean state, on a branch of its own.
3. Let the agent work. Don't interrupt it.
4. Review the diff. Look for: invented things, hidden errors, weakened tests, more than asked.
5. Compare it with your own solution. What's better in each of them?
6. Write down: how long did it take you to describe the task, and to check the result? Was it
   faster than doing it yourself?

If you don't have access to a coding agent, use a chat model and copy its answer into a file.
```

**Hints**

- `git diff --stat main` shows which files were changed.

**Expected result**

- An honest comparison with at least one thing that you'd never have noticed without reading the diff.
