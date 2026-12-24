# Exercises for Topic 08: Modules and packages

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Your own module | [`llm_utils.py`](llm_utils.py), [`ex1_main.py`](ex1_main.py) | solved and reviewed |
| Exercise 2 | Split one file into three | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Build a package | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Import detective | [`ex4.py`](ex4.py) | to do |
| Bonus | Load tools by name | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Your own module

**File:** [`llm_utils.py`](llm_utils.py), [`ex1_main.py`](ex1_main.py)

Put two functions into their own module and use them from a second file. Look at when the self-test at the bottom of the module runs.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 2: Split one file into three

**File:** [`ex2.py`](ex2.py)

1. The program below does everything in one file. Split it into prompts.py, costs.py and ex2.py.
2. ex2.py only imports and prints. The functions are in the other two files.
3. Both modules have a docstring and a small self-test under if __name__ == "__main__".
4. Importing the modules must not print anything.

**Hints**

- All three files are in this folder, so a simple "from costs import cost_of" works.

**You're done when**

- python ex2.py prints the prompt and the cost, and python costs.py runs only its self-test.

---

## Exercise 3: Build a package

**File:** [`ex3.py`](ex3.py)

1. Create a folder ask_app with __init__.py, prompts.py, model.py and main.py.
2. model.py contains generate(prompt), which returns "echo: " + the first 30 characters.
3. main.py builds a prompt, calls generate and prints the answer. Put this into a function main().
4. __init__.py makes generate available, so that "from ask_app import generate" works.
5. Start it from this folder with: python -m ask_app.main
6. Write the command you used and one import error that you ran into in a comment in ex3.py.

**Hints**

- Inside the package, import with the full name: from ask_app.prompts import build_prompt

**You're done when**

- python -m ask_app.main works, and "from ask_app import generate" works in ex3.py.

---

## Exercise 4: Import detective

**File:** [`ex4.py`](ex4.py)

1. For each situation below, write what goes wrong and how you'd repair it.
2. Try out at least two of them yourself and copy the real error message into a comment.

**Hints**

- Read the last line of the error message first.

**You're done when**

- You have a cause and a repair for all four.

---

## Bonus: Load tools by name

**File:** [`bonus.py`](bonus.py)

1. Write a module text_tools_plugin.py with two functions, shout(text) and count(text).
2. In bonus.py, load the module by its name as text, not with a normal import.
3. Build a dict of all its functions that don't start with an underscore, and call each of them with "hello".
4. Explain in a comment why loading a module whose name comes from a user is dangerous.

**Hints**

- importlib.import_module("name") returns the module.
- vars(module).items() gives you the names and values. callable(value) tells you whether it's a function.

**You're done when**

- Adding a third function to the module makes it appear without a change in bonus.py.
