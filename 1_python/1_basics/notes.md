# Lesson 1: Setup, variables, data types, strings, numbers, lists

**Exercises:** `ex1.py` to `ex4.py`, `bonus.py` in this folder.

---

## 1. Setup (Windows)

- Python 3.13 from python.org, with **"Add python.exe to PATH"** ticked during install.
- Check it: `py --version` and `python --version` in PowerShell.
- VS Code + the **Python** extension by Microsoft.
- A **virtual environment** per project, so each project gets its own private set of libraries and nothing clashes:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1          # prompt now starts with (.venv)
deactivate                          # leave it
```
- If PowerShell refuses to run the activate script: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, once.
- In VS Code: Ctrl+Shift+P → "Python: Select Interpreter" → pick the one inside `.venv`.
- Run a file: `python ex1.py`, or the ▶ button in VS Code.

---

## 2. Variables and data types

A variable is a labelled box: the name is the label, the value is what's inside. Python works out the type from the value.

| Type | Example | Used for |
|---|---|---|
| `str` | `"gpt-4o-mini"` | text, model names, prompts |
| `int` | `500` | whole numbers, token counts |
| `float` | `0.7` | decimals, temperature, scores |
| `bool` | `True` / `False` | flags like streaming on/off |

```python
model_name = "gpt-4o-mini"
max_tokens = 500
temperature = 0.7
is_streaming = True
print(type(max_tokens))   # <class 'int'>
```

**Converting types** (config files and `input()` always give you text):
```python
int("500")      # 500
float("0.7")    # 0.7
str(42)         # "42"
bool("")        # False  (empty string is falsy)
int("0.7")      # ValueError, go through float first: int(float("0.7"))
```

**Naming rules**
- `snake_case`, descriptive: `user_query`, not `x`.
- Booleans read like yes/no questions: `is_streaming`, `has_context`.
- Can't start with a digit. Don't reuse built-in names like `list`, `str`, `type`, `sum`.

**Why it matters:** every LLM API call is a bundle of these: model (str), max_tokens (int), temperature (float), stream (bool). Send `"500"` where an int is expected and the request fails.

---

## 3. Numbers

```python
10 / 3      # 3.333...  always a float
10 // 3     # 3         floor division (rounds down)
10 % 3      # 1         remainder
2 ** 10     # 1024      power
round(3.14159, 2)   # 3.14
0.1 + 0.2           # 0.30000000000000004, floats are approximate
1_000_000           # underscores make big numbers readable
```

`0.7` and `0.70` are the **same float**. The trailing zero only exists when you format it for printing.

**Cost maths** (providers charge per million tokens):
```python
cost = tokens / 1_000_000 * price_per_million
```

**Which rounding to use**
| Tool | 12.25 becomes | Use when |
|---|---|---|
| `round(x)` | 12 | displaying numbers |
| `x // 1` | 12 | you really want to drop the fraction |
| `math.ceil(x)` | 13 | limits and budgets: never under-count |

---

## 4. Strings

A string is a sequence of characters, positions start at 0. Strings are **immutable**: methods return a new string and leave the original alone.

```python
q = "  What is RAG?  "
q.strip()           # "What is RAG?"
q.lower(), q.upper()
q.replace("RAG", "an agent")
"RAG" in q          # True
len(q)              # 16
q.strip().endswith("?")   # True
"a,b,c".split(",")  # ['a', 'b', 'c']
q = q.strip()       # reassign if you want to keep the result
```

### f-strings
```python
name, score = "Asha", 0.87654
f"Hi {name}"                # Hi Asha
f"{score:.2f}"              # 0.88    2 decimals
f"{score:.2%}"              # 87.65%  percentage
f"{1234567.891:,.2f}"       # 1,234,567.89  thousands separator
f"{score=}"                 # score=0.87654  handy for debugging
```

### Multi-line prompts
```python
prompt = f"""You are a {role}.
Answer ONLY using the context below. If the answer is not there, say "I don't know".

Context:
{context}

Question: {user_question.strip()}"""
```
Start the text on the same line as `f"""`, otherwise the prompt begins with an empty line.

This role + rules + context + question layout is the skeleton of every RAG prompt. Pasting raw user text into a prompt is also where prompt injection starts, so this gets revisited in the security lessons.

---

## 5. Lists

Ordered, changeable (mutable), positions start at 0.

```python
models = ["gpt-4o-mini", "claude-haiku", "gemini-flash"]
models[0]          # first
models[-1]         # last
models[0:2]        # first two, end index not included
models[:3]         # first three
len(models)

models.append("llama")        # add to end
models.insert(0, "mistral")   # add at a position
models.remove("claude-haiku") # remove by value
last = models.pop()           # remove + return the last item
"gemini-flash" in models      # True

scores = [0.82, 0.91, 0.77]
sum(scores) / len(scores)     # average
max(scores), min(scores)
sorted(scores)                # NEW sorted list, original unchanged
sorted(scores, reverse=True)[:3]   # top 3
scores.sort()                 # sorts IN PLACE and returns None
```

**Copy trap**
```python
a = [3, 1, 2]
b = a          # NOT a copy, both names point at the same list
b.sort()
print(a)       # [1, 2, 3]  a changed too
b = a.copy()   # a real copy
```

**Why it matters:** chat APIs take a list of messages, retrieval returns a list of chunks, `ranked_chunks[:5]` gives the top 5.

---

## 6. Deep dive: how Python actually stores things

### Names point at objects
In Python a variable isn't really a box. It's a **name tag tied to an object** in memory. Two names can be tied to the same object.

```python
a = [1, 2]
b = a            # b is tied to the SAME list
id(a) == id(b)   # True, same object
a is b           # True
b.append(3)
print(a)         # [1, 2, 3]
```
- `==` asks "do they have equal values?"
- `is` asks "are they the very same object?" Use `is` only for `None`: `if x is None:`.

### Mutable vs immutable
| Immutable (can't change in place) | Mutable (can change in place) |
|---|---|
| `int`, `float`, `bool`, `str`, `tuple` | `list`, `dict`, `set` |

```python
s = "rag"
s.upper()       # returns "RAG", s is still "rag"
s = s.upper()   # now the name s points at a new string

nums = [3, 1, 2]
nums.sort()     # changes the list itself
```
This is why string methods always need reassigning, and why passing a list into a function lets the function change it.

### Dynamic typing
The type belongs to the **value**, not the name. The same name can later point at a different type:
```python
x = 5        # int
x = "five"   # now str, Python doesn't complain
```
Handy, but it's how bugs sneak in. Type hints (Lesson 3 and 6) help catch them.

---

## 7. Deep dive: `print()` and `input()`

```python
print("a", "b", "c")             # a b c   (separated by spaces)
print("a", "b", sep=" | ")       # a | b
print("loading", end="...")      # no newline at the end
print()                          # empty line

name = input("Your name: ")      # ALWAYS returns a str
age = int(input("Age: "))        # convert it yourself
```
If someone types `abc` for age, `int()` raises `ValueError`. Handling that cleanly is Lesson 4 (`try/except`).

---

## 8. Deep dive: string slicing and methods

Slicing is `text[start:stop:step]`. `stop` is **not included**.

```python
s = "embedding"
#    012345678
s[0]       # 'e'
s[-1]      # 'g'      last
s[0:5]     # 'embed'
s[5:]      # 'ding'   from 5 to the end
s[:3]      # 'emb'
s[-4:]     # 'ding'   last 4
s[::2]     # 'ebdig'  every 2nd char
s[::-1]    # 'gniddebme'  reversed
s[100]     # IndexError
s[2:100]   # 'bedding'  slicing never errors, it just stops at the end
```

### String methods you'll use constantly
| Method | Example | Result |
|---|---|---|
| `strip()` / `lstrip()` / `rstrip()` | `"  hi  ".strip()` | `"hi"` |
| `strip(chars)` | `"...hi?".strip(".?")` | `"hi"` |
| `lower()` / `upper()` / `title()` | `"rag".title()` | `"Rag"` |
| `replace(a, b)` | `"a-b".replace("-", "_")` | `"a_b"` |
| `split(sep)` | `"a,b".split(",")` | `['a', 'b']` |
| `split()` | `"a  b\nc".split()` | `['a', 'b', 'c']` (any whitespace) |
| `sep.join(list)` | `", ".join(["a", "b"])` | `"a, b"` |
| `startswith` / `endswith` | `"file.pdf".endswith(".pdf")` | `True` |
| `find(x)` | `"rag".find("g")` | `2` (or `-1` if missing) |
| `count(x)` | `"banana".count("a")` | `3` |
| `isdigit()` | `"123".isdigit()` | `True` |
| `splitlines()` | `"a\nb".splitlines()` | `['a', 'b']` |

`split` and `join` are opposites, and you'll use them all the time for chunking text:
```python
words = "the quick brown fox".split()   # ['the', 'quick', 'brown', 'fox']
" ".join(words[:2])                      # 'the quick'
```

### Escape characters
```python
"line1\nline2"   # \n new line
"col1\tcol2"     # \t tab
"He said \"hi\""  # \" quote inside quotes
r"C:\Users\bhara"  # raw string: backslashes are kept as-is (Windows paths, regex)
```

---

## 9. Deep dive: lists

### List methods
| Method | What it does | Returns |
|---|---|---|
| `append(x)` | add one item to the end | `None` |
| `extend(list)` | add every item from another list | `None` |
| `insert(i, x)` | add at position `i` | `None` |
| `remove(x)` | remove first matching value (error if missing) | `None` |
| `pop()` / `pop(i)` | remove + return last / item at `i` | the item |
| `index(x)` | position of first match | `int` |
| `count(x)` | how many times `x` appears | `int` |
| `sort()` / `sort(reverse=True)` | sort in place | `None` |
| `reverse()` | reverse in place | `None` |
| `copy()` | shallow copy | new list |
| `clear()` | empty it | `None` |

`append` vs `extend`:
```python
a = [1, 2]
a.append([3, 4])   # [1, 2, [3, 4]]   one item, which is a list
b = [1, 2]
b.extend([3, 4])   # [1, 2, 3, 4]
```

### Lists can hold anything, including other lists
```python
batch = [["doc1", 120], ["doc2", 340]]
batch[1][0]    # 'doc2'
batch[1][1]    # 340
```

### Combining and repeating
```python
[1, 2] + [3]      # [1, 2, 3]
[0] * 3           # [0, 0, 0]
```

### Slicing works on lists too
```python
chunks = ["c1", "c2", "c3", "c4", "c5"]
chunks[:3]     # top 3
chunks[-2:]    # last 2
chunks[::-1]   # reversed copy
```

---

## 10. Worked example: a tiny prompt-cost report

Everything from this lesson in one script.

```python
import math

model_name = "gpt-4o-mini"
input_price_per_million = 0.15
output_price_per_million = 0.60
chars_per_token = 4

questions = ["What is RAG?", "Explain embeddings simply", "Why chunk documents?"]
system_prompt = "You are a helpful AI tutor. Answer in 3 short bullet points."

prompts = []
for q in questions:   # loops are Lesson 2, preview here
    prompts.append(f"{system_prompt}\n\nQuestion: {q.strip()}")

total_input_tokens = math.ceil(len("".join(prompts)) / chars_per_token)
expected_output_tokens = 150 * len(prompts)

cost_usd = (
    total_input_tokens / 1_000_000 * input_price_per_million
    + expected_output_tokens / 1_000_000 * output_price_per_million
)

print(f"Model           : {model_name}")
print(f"Prompts         : {len(prompts)}")
print(f"Input tokens    : {total_input_tokens:,}")
print(f"Output tokens   : {expected_output_tokens:,}")
print(f"Estimated cost  : ${cost_usd:.6f}")
```

---

## Interview questions on this lesson

1. **Is Python compiled or interpreted?** Your `.py` file is compiled to bytecode, which the Python interpreter then runs. In everyday talk it's called interpreted.
2. **Mutable vs immutable types?** List, dict, set can change in place; int, float, str, tuple, bool can't.
3. **Difference between `==` and `is`?** Value equality vs same object.
4. **Why does `0.1 + 0.2 != 0.3`?** Floats are stored in binary and most decimals can't be represented exactly. Use `round()`, `math.isclose()`, or `decimal.Decimal` for money.
5. **How do you reverse a string?** `s[::-1]`.
6. **`append` vs `extend`?** One item vs every item of an iterable.
7. **`sort()` vs `sorted()`?** In place returning `None` vs new list, original untouched.
8. **What's a virtual environment and why use one?** An isolated set of installed packages per project, so versions don't clash.

---

## Mistakes I made (from code review)

- Wrote `temperature = 0.70` expecting it to print `0.70`. Formatting happens at print time: `f"{temperature:.2f}"`.
- Left a trailing space inside an f-string. Invisible, but it breaks exact string comparisons later (evals).
- **Monthly cost bug:** multiplied the cost of ONE request by days and rate, and forgot × requests per day. Printed ₹2.56 instead of ₹51,255. Always ask "does this number make sense?"
- `.2f` on a tiny value printed `0.00` and hid it. Use more decimals (`.6f`) for small amounts.
- Printed bare numbers with no labels. Every output gets a label.
- Stripped the question but not the role.
- Used `reverse= True`. Keyword arguments are written `reverse=True` (no spaces).

## Quick self-check

1. What do `f"{0.5:.1%}"` and `f"{1234567.891:,.2f}"` print?
2. `a = [3, 1, 2]; b = a; b.sort()`. What is `a`?
3. Why `math.ceil()` for token estimates?
4. What does `scores.sort()` return?
5. Difference between `10 / 4` and `10 // 4`?

<details>
<summary>Answers</summary>

1. `50.0%` and `1,234,567.89`
2. `[1, 2, 3]`, because `b = a` doesn't copy, both names share one list.
3. A partial token still costs a whole token. Rounding down would under-count and could break a limit.
4. `None`. It sorts the list in place.
5. `2.5` vs `2`.

</details>
