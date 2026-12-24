# Exercises for Topic 11: Files and paths

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Prompt library on disk | [`ex1.py`](ex1.py) | solved and reviewed |
| Exercise 2 | A log that grows | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | An overview of a folder | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Clean a file line by line | [`ex4.py`](ex4.py) | to do |
| Bonus | Prompts with versions | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Prompt library on disk

**File:** [`ex1.py`](ex1.py)

Save prompts to a text file, add one, load them again and print statistics.

The file contains the finished solution with comments. Cover it, write your own version from memory, and then compare.

---

## Exercise 2: A log that grows

**File:** [`ex2.py`](ex2.py)

1. Write log(message). It adds one line to app.log next to the script, with the time in front.
2. Write last_lines(n), which returns the last n lines as a list.
3. Write count_level(level), which counts the lines that contain a level, such as "ERROR".
4. If the file doesn't exist yet, last_lines and count_level return [] and 0.
5. Run the script twice and show that the first lines are still there.

**Hints**

- Mode "a" adds at the end.
- datetime.now().strftime("%H:%M:%S") gives the time as text.

**You're done when**

- After the second run, the file has twice as many lines.

---

## Exercise 3: An overview of a folder

**File:** [`ex3.py`](ex3.py)

1. The code below creates a small folder with documents.
2. Print for each .md file: the path from the start folder, the number of words, and "EMPTY" if there's no text in it.
3. Print the number of files per ending, for example {".md": 3, ".txt": 1}.
4. Print the file with the most words.

**Hints**

- sorted(folder.rglob("*.md")) finds them in a fixed order.
- path.suffix is the ending. path.is_file() skips folders.

**You're done when**

- Three .md files are listed, and one of them is marked as EMPTY.

---

## Exercise 4: Clean a file line by line

**File:** [`ex4.py`](ex4.py)

1. Read raw_log.txt line by line, and write the cleaned lines to clean_log.txt at the same time.
2. Remove spaces at both ends, skip empty lines, and skip a line that's the same as the one before.
3. Never have the whole file in memory: no read(), no readlines(), no list with all the lines.
4. Print how many lines were read, written and skipped.

**Hints**

- You can open two files in one with statement: with open(a) as source, open(b, "w") as target:
- Remember only the previous line in a variable.

**You're done when**

- 7 lines are read, 4 are written, and 3 are skipped.

---

## Bonus: Prompts with versions

**File:** [`bonus.py`](bonus.py)

1. Write save_prompt(name, text). It saves name_v1.txt, and the next time name_v2.txt, and so on. An old version is never overwritten.
2. If the text is the same as in the newest version, nothing is saved.
3. Write load_prompt(name, version=None). Without a version, it returns the newest.
4. Unknown names give a FileNotFoundError that lists the available names.

**Hints**

- The number is behind the last "_v" in path.stem.
- Sort by number and not by text, otherwise v10 comes before v2.

**You're done when**

- After saving 11 different texts, load_prompt returns number 11 and not number 9.
