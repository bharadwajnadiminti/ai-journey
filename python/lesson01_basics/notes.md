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
