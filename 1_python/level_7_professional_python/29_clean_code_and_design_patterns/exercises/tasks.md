# Exercises for Topic 29: Clean code and design patterns

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Tidy up your own code | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | From a file to a project | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Two providers, one interface | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Exchange the rule | [`ex4.py`](ex4.py) | to do |
| Bonus | Review a pull request | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Tidy up your own code

**File:** [`ex1.py`](ex1.py)

1. Copy your solution of the bonus exercise from Topic 12 (the eval pipeline with JSONL) into this file.
2. Improve it with the rules from the notes: names, small functions, special cases first, no numbers without a name.
3. Write three asserts BEFORE you start, so that you notice if the behaviour changes.
4. Write in a comment at the top which three changes brought the most.

**Hints**

- Look for blocks with a comment above them. The comment is often a good name for a function.

**You're done when**

- No function is longer than 20 lines, and the output is the same as before.

---

## Exercise 2: From a file to a project

**File:** [`ex2.py`](ex2.py)

1. Turn the program from exercise 1 into a small project in the folder ex2_project, with src/, tests/ and pyproject.toml.
2. Divide it into modules by responsibility: loading, scoring, report, command line.
3. Write at least 5 tests.
4. It must start with one command, and that command is in a short README.md.
5. Run ruff check and ruff format, and repair what it finds.
6. Write in this file (ex2.py) as a comment how you divided it, and why.

**Hints**

- uv init --package creates the structure.

**You're done when**

- Somebody else can start the project by reading only the README.

---

## Exercise 3: Two providers, one interface

**File:** [`ex3.py`](ex3.py)

1. The two classes below come from two invented providers and can't be changed. Write an adapter for each, with generate(prompt) -> str.
2. Write a factory create_model(name), which knows both names and gives a helpful error for unknown ones.
3. Write FallbackLLM(first, second), which tries the second one if the first one fails. It also has generate.
4. Write a function answer(question, model) that doesn't notice any difference.

**Hints**

- The adapter keeps the foreign object inside and translates the call and the answer.

**You're done when**

- answer works with both adapters and with FallbackLLM, and no "if provider ==" appears outside the factory.

---

## Exercise 4: Exchange the rule

**File:** [`ex4.py`](ex4.py)

1. The function below has a chain of if for each way of cutting a text. Rewrite it with the strategy pattern: every way is its own function.
2. A dict connects names and functions. A new way is a new entry, and nothing else changes.
3. Add a third way: by_paragraph (at empty lines).
4. An unknown name gives an error that lists the available ones.
5. Show with asserts that the old two ways give the same result as before.

**Hints**

- You know the dict of functions from the tools of an agent.

**You're done when**

- split itself has no if left for the individual ways.

---

## Bonus: Review a pull request

**File:** [`bonus.py`](bonus.py)

1. Read the code below as if a colleague had sent it to you. Write at least 8 comments: what's the problem, why does it matter, and what do you suggest?
2. Mark each one as "must" or "idea".
3. Then write your own version, with tests.

**Hints**

- Look for: secrets, SQL, errors that disappear, default values, names, dependencies, and what happens when nothing is found.

**You're done when**

- You've found the security problems, and your version can be tested without a database or a model.
