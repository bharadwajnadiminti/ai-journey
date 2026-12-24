# Exercises for Topic 01: Setup and variables

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Model config card | [`ex1.py`](ex1.py) | solved and reviewed |
| Exercise 2 | Settings that arrive as text | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Swap the models | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Ask for a question | [`ex4.py`](ex4.py) | to do |
| Bonus | Find the seven mistakes | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Model config card

**File:** [`ex1.py`](ex1.py)

Store the settings of a model call in variables of the right type and print them as a tidy card.

**Hints**

- Text, float, int and bool: decide for each setting which one it is.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 2: Settings that arrive as text

**File:** [`ex2.py`](ex2.py)

1. The four values below arrive as text, as they would from environment variables.
2. Convert each one to the right type: str, float, int, bool.
3. Print each value together with its type.
4. Show in a comment why bool(raw_stream) gives the wrong answer.

**Hints**

- type(x).__name__ gives the name of a type as text.
- For the boolean, compare the text: raw_stream.lower() == "true".

**You're done when**

- The output shows str, float, int and bool, and stream is False.

---

## Exercise 3: Swap the models

**File:** [`ex3.py`](ex3.py)

1. The production model has to become the backup, and the backup the production model.
2. Do it once with a third variable, and once in one line without it.
3. Print both variables before and after, with labels.

**Hints**

- Python can assign two names at the same time: a, b = 1, 2.

**You're done when**

- Both ways give the same result.

---

## Exercise 4: Ask for a question

**File:** [`ex4.py`](ex4.py)

1. Ask the person for a question and for the maximum number of words in the answer.
2. Remove the spaces at both ends of the question.
3. Print a line such as: Question: "What is RAG?" (at most 50 words, about 200 characters)
4. For the characters, calculate with 4 characters per word.

**Hints**

- input() gives text, so the number has to be converted before you calculate.

**You're done when**

- Entering 50 gives 200, and not "50505050".

---

## Bonus: Find the seven mistakes

**File:** [`bonus.py`](bonus.py)

1. The code in the text below contains seven problems: some stop the program, others are bad style.
2. Write a corrected version that runs, and note next to each line what was wrong.

**Hints**

- Check the names, the types, and whether every line can really run.
- One name hides a function that Python already has.

**You're done when**

- Your version runs without an error, and you've listed seven problems.
