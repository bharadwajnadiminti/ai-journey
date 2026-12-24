# Exercises for Topic 14: Dataclasses

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Document | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Shorten a long class | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | A grid of experiments | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Nested data from JSON | [`ex4.py`](ex4.py) | to do |
| Bonus | Your own small dataclass | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Document

**File:** [`ex1.py`](ex1.py)

Write a dataclass for documents with a list of tags, a check for empty text, and a way to JSON and back.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: Shorten a long class

**File:** [`ex2.py`](ex2.py)

1. Rewrite the class below as a dataclass. The behaviour must stay the same.
2. Compare the number of lines and write it in a comment.
3. Create two equal objects and show with == that they're equal.
4. Make sure that print doesn't show the long text, only the name and the length.

**Hints**

- field(repr=False) hides a field.
- A calculated value can be a @property. Properties aren't shown by the generated __repr__, so think about how the length gets in.

**You're done when**

- print shows the name and the length, but not the text.

---

## Exercise 3: A grid of experiments

**File:** [`ex3.py`](ex3.py)

1. Write a frozen dataclass RunConfig with model, temperature and top_k.
2. Create a baseline, and three variants with replace. Each variant changes exactly one field.
3. Store the accuracies in a dict with the config as the key.
4. Print the difference from the baseline for each variant, for example "top_k=10: +0.03".
5. Try to change the baseline and catch the error.

**Hints**

- Compare two configs field by field: asdict(a) and asdict(b).
- f"{value:+.2f}" always shows the sign.

**You're done when**

- Each line names only the field that's different.

---

## Exercise 4: Nested data from JSON

**File:** [`ex4.py`](ex4.py)

1. Write dataclasses TestCase(question, expected) and Dataset(name, cases).
2. Write a function dataset_from_dict(data) that also turns the inner dicts into TestCase objects.
3. TestCase raises a ValueError if the question is empty.
4. Load the data below. Print the type of the first case.
5. Convert the dataset back to a dict and compare it with the original.

**Hints**

- Dataset(**data) alone leaves the inner values as dicts.
- asdict also converts the objects inside.

**You're done when**

- The type is TestCase, and the comparison prints True.

---

## Bonus: Your own small dataclass

**File:** [`bonus.py`](bonus.py)

1. Write a function describe(cls) that returns the fields of any dataclass as text, for example "model: str, temperature: float = 0.2".
2. Write load(cls, data), which creates an object from a dict, ignores unknown keys, and names all the missing ones in one ValueError.
3. Test both with two different dataclasses.

**Hints**

- dataclasses.fields(cls) gives you name, type and default of each field.
- A field without a default has the value dataclasses.MISSING.

**You're done when**

- load works for both classes without knowing them.
