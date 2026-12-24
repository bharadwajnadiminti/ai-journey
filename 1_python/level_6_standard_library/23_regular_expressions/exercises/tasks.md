# Exercises for Topic 23: Regular expressions

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Extend the redaction | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Read the logs | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Find the sources in an answer | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Clean text from a PDF | [`ex4.py`](ex4.py) | to do |
| Bonus | A small tokenizer | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Extend the redaction

**File:** [`ex1.py`](ex1.py)

1. Write redact(text), which replaces e-mail addresses with [EMAIL] and phone numbers with ten digits with [PHONE].
2. Add Indian PAN numbers (5 letters, 4 digits, 1 letter) as [PAN], and dates such as 22/12/2026 as [DATE].
3. Write at least 6 test cases as pairs of input and expected output. In 2 of them, NOTHING may be replaced.
4. Print for each case whether it's right.

**Hints**

- \b at both ends prevents matches in the middle of a longer number.
- In what order do the rules have to run so that they don't disturb each other?

**You're done when**

- All 6 cases are right, including an order number with 12 digits that stays as it is.

---

## Exercise 2: Read the logs

**File:** [`ex2.py`](ex2.py)

1. Write ONE pattern with named groups for time, level, model and seconds.
2. Turn every line that fits into a dict. seconds is a float, or None if it's missing.
3. Collect the lines that don't fit in a list, and print them.
4. Print the average time per model.

**Hints**

- An optional part: (?: took (?P<seconds>[\d.]+)s)?
- Use fullmatch, so that you notice if something is left over.

**You're done when**

- 3 lines are read, 1 line doesn't fit, and small has an average of 1.0 s.

---

## Exercise 3: Find the sources in an answer

**File:** [`ex3.py`](ex3.py)

1. The model marks its sources as [1] or [2, 3]. Find all the numbers in an answer, each one once and sorted.
2. Report numbers for which there's no document.
3. Replace the marks with the file names, for example [hr.pdf].
4. Print the answer without any marks and without double spaces.

**Hints**

- re.sub also accepts a function instead of a text. It receives the match.
- First find the bracket with everything in it, and then the numbers inside.

**You're done when**

- 1, 2 and 5 are found, and 5 is reported as unknown.

---

## Exercise 4: Clean text from a PDF

**File:** [`ex4.py`](ex4.py)

1. Clean the text: remove the header lines and page numbers, join words that were cut, and turn single line breaks into spaces.
2. Paragraphs, with an empty line between them, must be kept.
3. Turn the bullet points into lines that begin with "- ".
4. Write in a comment one case in which your rules would damage a text.

**Hints**

- Work in small steps, and print the result after every step.
- flags=re.MULTILINE makes ^ and $ work for every line.

**You're done when**

- The result has 2 paragraphs and 2 bullet points, and "remote" is one word again.

---

## Bonus: A small tokenizer

**File:** [`bonus.py`](bonus.py)

1. Cut a mathematical expression such as "3.5 * (tokens + 20)" into parts: numbers, names, operators and brackets.
2. Each part is returned as a pair: (kind, text).
3. Unknown characters raise a ValueError with their position.
4. Add support for text in quotation marks.

**Hints**

- One pattern with a named group for each kind, connected with |. match.lastgroup tells you which one it was.
- Go through the text with pattern.match(text, position), so that you notice gaps.

**You're done when**

- "3 $ 4" gives an error that names position 2.
