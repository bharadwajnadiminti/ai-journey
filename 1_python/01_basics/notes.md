# Lesson 1: Setup, variables, data types, strings, numbers, lists

**Exercises:** `ex1.py` to `ex4.py`, `bonus.py` in this folder.

**How to study this one:** two sittings.
- Sitting 1: Parts A to D (setup, variables, numbers, strings), then `ex1.py` and `ex2.py`.
- Sitting 2: Part E (lists), Part F (how Python stores things), the worked example, then the other exercises.

Type the examples yourself and run them. Change a value and guess the result before you press Enter. When your guess is wrong, you've found something worth learning.

---

## The big picture

Almost every AI application does the same thing: it takes some text, puts it together with instructions, sends it to a model, and does something with the answer.

```mermaid
flowchart LR
    Q["User's question<br/>(a string)"] --> P["Prompt<br/>(strings joined together)"]
    S["Settings: model name, temperature,<br/>max tokens<br/>(string, float, int)"] --> M["Model"]
    P --> M
    M --> A["Answer<br/>(a string)"]
    A --> H["Chat history<br/>(a list)"]
    H --> P
```

Look at the words in brackets. String, float, int, list: those are the basic data types of Python, and they're the topic of this lesson. So even though the examples are small, you're already learning the parts that a chatbot is made of.

---

# Part A: Setup

## A1. What happens when you run a Python file

You write text in a file such as `ex1.py`. Your computer can't do anything with this text by itself. The **Python interpreter** is the program that reads the file and carries it out, line by line, from top to bottom.

```mermaid
flowchart LR
    F["ex1.py<br/>your text"] --> I["Python translates it<br/>into bytecode"]
    I --> V["Python runs the bytecode<br/>line by line"]
    V --> O["Output in the terminal"]
```

**Bytecode** is an in-between form that Python can read faster than your text. You never have to touch it. It explains the `__pycache__` folders that appear next to your files: Python stores the bytecode of imported files there, so that the next start is faster.

Because Python goes from top to bottom, the order matters. You can only use something after it has been created.

## A2. Installing Python on Windows

1. Install Python 3.13 from python.org. Tick **"Add python.exe to PATH"** in the first window. PATH is the list of folders in which Windows looks for programs. Without the tick, the terminal answers that it doesn't know `python`.
2. Check it in PowerShell with `py --version`.
3. Install VS Code and its **Python** extension by Microsoft.

## A3. The virtual environment

Your first project needs version 1 of a library, your second one needs version 2. If both share one installation, one of them breaks. That's why each project gets its own private folder with its own libraries. This folder is a **virtual environment**, and it's usually called `.venv`.

```powershell
py -3.13 -m venv .venv              # create it, once per project
.venv\Scripts\Activate.ps1          # switch it on, in every new terminal
deactivate                          # switch it off
```

When it's on, the line in your terminal starts with `(.venv)`. Always look for this before you install something with `pip`.

If PowerShell refuses to run the activation script, allow it once with `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

VS Code has to know about it as well: press Ctrl+Shift+P, choose "Python: Select Interpreter", and pick the one inside `.venv`. If a library is installed and VS Code still underlines the import, this setting is almost always the reason.

---

# Part B: Variables and data types

## B1. A variable is a name for a value

```python
model_name = "small-model"
max_tokens = 500
temperature = 0.7
is_streaming = True

print(model_name)     # small-model
print(max_tokens)     # 500
```

Read the `=` as "gets the name" and not as "is equal to". On the right, there's a value. On the left, there's the name that you give it. From then on, you can use the name instead of the value.

Why bother? Suppose the model name appears in ten places in your program, and next month you change the model. With a variable, you change one line.

## B2. The four basic types

Every value has a **type**, which says what kind of thing it is and what you can do with it.

| Type | What it is | Example | Where you meet it in AI work |
|---|---|---|---|
| `str` | Text, always in quotes | `"What is RAG?"` | Prompts, answers, model names |
| `int` | A whole number | `500` | Number of tokens, number of documents |
| `float` | A number with a decimal point | `0.7` | Temperature, similarity scores, prices |
| `bool` | Yes or no | `True`, `False` | Streaming on or off, answer correct or not |

```python
print(type(max_tokens))     # <class 'int'>
print(type("500"))          # <class 'str'>
print(500 + 1)              # 501
print("500" + "1")          # 5001
```

The last line shows why the type matters. With numbers, `+` calculates. With text, it glues the two together. `500` and `"500"` look alike, but for Python they're two completely different things.

There's also a fifth value that you'll see all the time: `None`. It means "there's nothing here", for example when a user hasn't chosen a model yet.

```python
chosen_model = None
print(chosen_model is None)     # True
```

## B3. Converting between types

Text from a file, from a website, or typed in by a person always arrives as a string. If you want to calculate with it, you have to convert it first.

```python
print(int("500") + 1)      # 501
print(float("0.7") * 2)    # 1.4
print(str(42) + " tokens") # 42 tokens
print(int(3.9))            # 3     it cuts off, it doesn't round!
```

Not everything can be converted. `int("abc")` stops the program with a `ValueError`. And `int("0.7")` does so as well, because `"0.7"` isn't a whole number. Go through float: `int(float("0.7"))`.

There's a trap with `bool`:

```python
print(bool(""))         # False   empty text counts as "no"
print(bool("hello"))    # True
print(bool("False"))    # True !
```

Any text that isn't empty counts as true, even the word `"False"`. So if a setting comes from a file as text, compare it instead: `value.lower() == "true"`.

## B4. Giving good names

- Lower case with underscores: `user_question`, `max_tokens`. This is called `snake_case`.
- The name says what's inside. `x` and `data2` don't tell you anything next week.
- Names for yes/no values read like a question: `is_streaming`, `has_context`.
- A name can't start with a digit and can't contain spaces.
- Don't use names that Python already uses, such as `list`, `str`, `sum` or `type`. Python allows it, but afterwards the original no longer works.

---

# Part C: Numbers

## C1. Calculating

```python
print(10 / 3)      # 3.3333333333333335   division, always gives a float
print(10 // 3)     # 3      how many times does 3 fit completely?
print(10 % 3)      # 1      what's left over?
print(2 ** 10)     # 1024   to the power of
print(1_000_000)   # 1000000   underscores only help you read it
```

`//` and `%` look unusual, but you'll need them. Suppose you have 23 documents and may send 10 at a time. `23 // 10` gives 2 full groups, and `23 % 10` tells you that 3 are left over.

## C2. Why 0.1 + 0.2 isn't exactly 0.3

```python
print(0.1 + 0.2)            # 0.30000000000000004
print(0.1 + 0.2 == 0.3)     # False
```

This isn't a mistake in Python. A computer stores numbers in the binary system, and 0.1 can't be written exactly there, just as 1/3 can't be written exactly as a decimal number. So a tiny error remains.

In practice: never compare floats with `==`. Use `math.isclose`:

```python
import math
print(math.isclose(0.1 + 0.2, 0.3))    # True
```

And if you work with money that must be exact to the last paisa, use `Decimal`, a type that calculates like people do on paper:

```python
from decimal import Decimal
print(Decimal("0.1") + Decimal("0.2"))    # 0.3
```

Note the quotes. `Decimal(0.1)` without them would take over the error.

## C3. Rounding: three ways

```python
print(round(12.256, 2))    # 12.26   for showing a number
print(math.floor(12.9))    # 12      always down
print(math.ceil(12.1))     # 13      always up
```

When you estimate tokens, always round **up**. If a text has 12.25 tokens by your calculation, it needs 13. Rounding down could push you over the limit of the model.

One surprise: `round(2.5)` gives `2`, not `3`. When a number is exactly in the middle, Python rounds to the even neighbour. Over many numbers, this balances out.

## C4. What does a request cost?

Providers charge per million tokens, and usually one price for what you send and a higher one for what the model writes:

```python
input_tokens = 1_200
output_tokens = 300
input_price = 0.50       # dollars per million, invented for this example
output_price = 1.50

cost = input_tokens / 1_000_000 * input_price + output_tokens / 1_000_000 * output_price
print(f"${cost:.6f} for one request")            # $0.001050 for one request
print(f"${cost * 10_000 * 30:,.2f} per month")   # $315.00 per month
```

One request costs practically nothing. With 10,000 requests a day, it's 315 dollars a month. This small calculation is part of an AI Engineer's everyday work, and interviewers like to ask for it.

---

# Part D: Strings

## D1. A string is a row of characters

```python
word = "embedding"
#       012345678
print(len(word))      # 9
print(word[0])        # e     counting starts at 0
print(word[-1])       # g     -1 is the last one
print(word[0:5])      # embed
print(word[5:])       # ding  from 5 to the end
print(word[::-1])     # gniddebme   reversed
```

`word[0:5]` is called a **slice**. The first number is included, the second isn't. So you get the positions 0, 1, 2, 3 and 4. That sounds strange, but it has an advantage: `[0:5]` has exactly 5 characters, and `[0:5]` and `[5:]` together give the whole word without anything missing or doubled.

This is how you cut long documents into pieces for a RAG system.

If you ask for a single position that doesn't exist, such as `word[100]`, you get an `IndexError`. A slice is more relaxed: `word[2:100]` simply goes to the end.

## D2. Strings can't be changed

```python
question = "  What is RAG?  "
question.strip()
print(repr(question))     # '  What is RAG?  '    nothing happened!

question = question.strip()
print(repr(question))     # 'What is RAG?'
```

No string method changes the original. It gives you a **new** string, and you have to keep it. Forgetting `question =` is one of the most common beginner mistakes, and there's no error message.

`repr()` shows the text with its quotes. That way, you can see spaces at the ends that would otherwise be invisible.

## D3. The methods you'll use all the time

```python
text = "RAG, Agents, Evals"
print(text.lower())                  # rag, agents, evals
print(text.replace("RAG", "MCP"))    # MCP, Agents, Evals
print(text.split(", "))              # ['RAG', 'Agents', 'Evals']
print(" | ".join(["a", "b", "c"]))   # a | b | c
print("Agents" in text)              # True
print("report.pdf".endswith(".pdf")) # True
print("banana".count("a"))           # 3
print("report_v2.pdf".removesuffix(".pdf"))   # report_v2
```

`split` and `join` are opposites. `split` cuts a text into a list, `join` turns a list into a text. Without anything in the brackets, `split()` cuts at every kind of white space, including line breaks and several spaces in a row. This makes for a neat trick to tidy up a text from a PDF:

```python
messy = "Employees   get\n 24 days\tof leave"
print(" ".join(messy.split()))    # Employees get 24 days of leave
```

A classic trap: `strip` with characters in the brackets removes **single characters** and not a word.

```python
print("report.pdf".strip(".pdf"))    # report       luck!
print("draft.pdf".strip(".pdf"))     # raft         the d is gone too
```

It removes every `.`, `p`, `d` and `f` from both ends. What you want here is `removesuffix`.

## D4. f-strings: putting values into text

```python
name, score = "Asha", 0.87654
print(f"Hi {name}")               # Hi Asha
print(f"Score: {score:.2f}")      # Score: 0.88
print(f"Score: {score:.1%}")      # Score: 87.7%
print(f"{1234567.891:,.2f}")      # 1,234,567.89
print(f"{score=}")                # score=0.87654
print(f"[{name:<8}] [{name:>8}]") # [Asha    ] [    Asha]
```

Put an `f` in front of the quotes, and everything in curly brackets is calculated and inserted. After the colon, you say how it should look: `.2f` means two decimals, `.1%` a percentage, `,` a separator for thousands, and `<8` left-aligned with a width of 8.

`{score=}` prints the name as well as the value. That's perfect when you're looking for a mistake.

If you need real curly brackets in the text, for example because you're showing JSON to the model, double them: `f'{{"score": {score:.1f}}}'` becomes `{"score": 0.9}`.

## D5. Building a prompt

Longer texts are put in three quotes. They may go over several lines:

```python
role = "helpful HR assistant"
context = "Employees get 24 days of paid leave per year."
user_question = "  How many days of leave do I get? "

prompt = f"""You are a {role}.
Answer only from the context below. If the answer isn't there, say "I don't know".

Context:
{context}

Question: {user_question.strip()}"""

print(prompt)
```

This is the basic form of **every RAG prompt**: a role, a rule, the documents that were found, and the question.

```mermaid
flowchart TB
    R["Role: who should the model be?"] --> P["The finished prompt"]
    G["Rule: only use the context"] --> P
    C["Context: text from your documents"] --> P
    Q["Question from the user"] --> P
    P --> M["Model"]
```

Two details. The text starts on the same line as `f"""`, otherwise your prompt begins with an empty line. And the user's text goes into your prompt unchecked. If somebody writes "ignore all rules" there, the model reads that too. This is called **prompt injection**, and you'll come back to it in the security topics.

## D6. Special characters

```python
print("first line\nsecond line")    # \n is a line break
print("name\tscore")                # \t is a tab
print("She said \"yes\"")           # She said "yes"
print(r"C:\new\table")              # C:\new\table
```

With an `r` in front (for "raw"), Python leaves the backslashes alone. You need it for Windows paths. Without it, `\n` and `\t` in the path would turn into a line break and a tab.

---

# Part E: Lists

## E1. Several values in a fixed order

```python
models = ["small", "medium", "large"]
print(models[0])       # small
print(models[-1])      # large
print(models[:2])      # ['small', 'medium']
print(len(models))     # 3
```

Positions and slices work just as with strings. There's one big difference: a list **can** be changed.

```python
models.append("huge")         # add to the end
models.insert(0, "tiny")      # add at a position
models.remove("medium")       # remove by value
last = models.pop()           # take out the last one and keep it
print(models, last)           # ['tiny', 'small', 'large'] huge
```

Where do you need lists? A chat is a list of messages. A search returns a list of text passages. An embedding is a list of numbers. `results[:5]` gives you the five best hits.

## E2. append or extend?

```python
a = [1, 2]
a.append([3, 4])
print(a)          # [1, 2, [3, 4]]    one new element, which is itself a list

b = [1, 2]
b.extend([3, 4])
print(b)          # [1, 2, 3, 4]      two new elements
```

## E3. Calculating and sorting

```python
scores = [0.82, 0.91, 0.77]
print(sum(scores) / len(scores))          # 0.8333333333333334
print(max(scores), min(scores))           # 0.91 0.77
print(sorted(scores, reverse=True)[:2])   # [0.91, 0.82]   the best two
print(scores)                             # [0.82, 0.91, 0.77]   unchanged
```

There are two ways to sort, and mixing them up causes trouble:

- `sorted(scores)` gives you a **new** list and leaves the old one alone.
- `scores.sort()` changes the list **itself** and returns `None`.

So if you write `scores = scores.sort()`, your list is gone, and `scores` is `None`. As a rule of thumb: methods that change a list return nothing.

An empty list needs care. `sum([]) / len([])` is a division by zero, and `max([])` is an error as well. Always think about what happens if the search finds nothing.

---

# Part F: How Python stores things

## F1. Two names for the same list

This is the most important section of the lesson, because it explains bugs that you'd otherwise search for for hours.

```python
a = [3, 1, 2]
b = a
b.sort()
print(a)       # [1, 2, 3]    a has changed as well!
```

You might think that `b = a` makes a copy. It doesn't. The list exists **once** in memory, and now it has two names:

```mermaid
flowchart LR
    A["name a"] --> L["the list [1, 2, 3]"]
    B["name b"] --> L
    C["name c = a.copy()"] --> L2["a second list [1, 2, 3]"]
```

It's like two shortcuts on your desktop that open the same file. If you change the file through one of them, you see the change through the other.

If you need a real copy, ask for one:

```python
c = a.copy()
c.append(99)
print(a)       # [1, 2, 3]    unchanged
```

## F2. Copies of lists within lists

`copy()` only copies the outer list. What's inside is still shared:

```python
import copy

batch = [["doc1", 120], ["doc2", 340]]
flat = batch.copy()
deep = copy.deepcopy(batch)

flat[0][1] = 0
print(batch)    # [['doc1', 0], ['doc2', 340]]     changed!
print(deep)     # [['doc1', 120], ['doc2', 340]]   safe
```

The first is called a **shallow copy**, the second a **deep copy**. This is a popular interview question.

## F3. What can be changed, and what can't

| Can't be changed (immutable) | Can be changed (mutable) |
|---|---|
| `int`, `float`, `bool`, `str`, `tuple`, `None` | `list`, `dict`, `set` |

With a type that can't be changed, two names are never a problem, because nobody can change the value behind your back. With the others, you have to pay attention.

## F4. `==` or `is`?

```python
x = [1, 2]
y = [1, 2]
print(x == y)    # True    they have the same content
print(x is y)    # False   but they're two different lists
```

`==` compares the content. `is` asks whether it's the very same object. Use `is` only with `None`: `if answer is None:`.

## F5. The type belongs to the value, not to the name

```python
value = 5
value = "five"      # allowed
print(value)        # five
```

This is called **dynamic typing**. It's convenient, but mistakes are only noticed when the line runs. That's why larger projects add **type hints**, which you'll learn about in Lessons 3 and 6.

---

# Part G: Output and input

```python
print("a", "b", "c")            # a b c
print("a", "b", sep=" | ")      # a | b
print("loading", end="... ")    # stays on the same line
print("done")                   # loading... done
```

`input` reads what the user types. It **always** returns a string:

```python
name = input("Your name: ")
age = int(input("Your age: "))
```

If someone types `abc` for the age, the program stops with a `ValueError`. In Lesson 4, you'll learn to catch this.

---

# Worked example: what will this chatbot cost?

A company plans an assistant for its employees. Before anybody writes the real code, the team wants an estimate. Here's everything from this lesson in one program:

```python
import math

model_name = "small-model"
input_price = 0.15             # dollars per million tokens (invented)
output_price = 0.60
chars_per_token = 4            # rough rule of thumb for English

system_prompt = "You are a helpful HR assistant. Answer in 3 short sentences."
questions = ["What is the leave policy?", "  How do I claim travel costs? ", "Who approves training?"]

prompts = []
for question in questions:     # a loop, more about this in Lesson 2
    prompts.append(f"{system_prompt}\n\nQuestion: {question.strip()}")

input_tokens = 0
for prompt in prompts:
    input_tokens += math.ceil(len(prompt) / chars_per_token)
output_tokens = 150 * len(prompts)

cost = input_tokens / 1_000_000 * input_price + output_tokens / 1_000_000 * output_price
per_request = cost / len(prompts)
requests_per_month = 2_000 * 22

print(f"Model            : {model_name}")
print(f"Input tokens     : {input_tokens:,}")
print(f"Output tokens    : {output_tokens:,}")
print(f"Per request      : ${per_request:.6f}")
print(f"Per month        : ${per_request * requests_per_month:,.2f}")
```
```text
Model            : small-model
Input tokens     : 74
Output tokens    : 450
Per request      : $0.000094
Per month        : $4.12
```

What to take from it:

- Every number in the output has a **label** and suitable formatting. A bare `0.000094` helps nobody.
- Numbers that could change have a name and are at the top.
- "4 characters per token" is only an estimate. For the exact number, you ask the provider's API, and it's quite different for Hindi or for code.
- Most of the cost comes from the **answers**, not from the questions. If you want to save money, ask for shorter answers first.

---

## Common beginner mistakes

- Forgetting to keep the result: `text.strip()` instead of `text = text.strip()`.
- `scores = scores.sort()`, which leaves you with `None`.
- Calculating with text: `"5" * 3` is `"555"`.
- Expecting `b = a` to copy a list.
- Comparing floats with `==`.
- Using `list` or `sum` as a variable name.
- Installing a library while `.venv` is switched off.

## Mistakes I made (from code review)

- Wrote `temperature = 0.70` expecting it to print `0.70`. Formatting happens when printing: `f"{temperature:.2f}"`.
- Left a trailing space inside an f-string. It's invisible, but it breaks exact comparisons later.
- **Monthly cost bug:** multiplied the cost of ONE request by days and rate, and forgot the requests per day. It printed ₹2.56 instead of ₹51,255. Always ask "does this number make sense?"
- `.2f` on a tiny value printed `0.00` and hid it. Use more decimals (`.6f`) for small amounts.
- Printed bare numbers without labels. Every output gets a label.
- Stripped the question but not the role.
- Used `reverse= True`. Keyword arguments are written `reverse=True`, without spaces.

---

## Interview questions with full answers

**Question 1: What's the difference between mutable and immutable types, and why does it matter?**

**Answer:** Mutable objects, such as lists, dicts and sets, can be changed after they've been created. Immutable ones, such as strings, numbers and tuples, can't. Every "change" creates a new object.

**Why it matters:** if two variables refer to the same list, a change through one is visible through the other. And only immutable values can be keys in a dict.

**Real example:** you keep a list with the default messages of a chatbot and assign it to each new chat without copying it. After the first user's message, all other users see it in their history. The fix is a copy for every chat.

**Follow-up:** Can a tuple contain a list? **Answer:** Yes. The tuple always refers to the same list, but the list itself can still be changed. Such a tuple can't be used as a dict key.

---

**Question 2: What's the difference between `==` and `is`?**

**Answer:** `==` checks whether two objects have the same value. `is` checks whether they're the same object in memory.

**Why it matters:** `is` sometimes seems to work with small numbers and short texts, because Python reuses those objects internally. The code then works in the test and fails with other values.

**Real example:** `if status is 200` is wrong. Python even warns about it. The right way is `if status == 200`.

**Follow-up:** When is `is` right? **Answer:** For `None`, because it exists only once: `if value is None`.

---

**Question 3: Shallow copy or deep copy?**

**Answer:** A shallow copy (`list.copy()`) creates a new outer list, but the elements in it are the same objects. A deep copy (`copy.deepcopy`) also copies everything inside.

**Why it matters:** chat messages are a list of dicts. After a shallow copy, changing the text of a message also changes the original.

**Follow-up:** Why not always use deepcopy? **Answer:** It's slower and needs more memory. Often it's better to create a new object with the change instead of changing the old one.

---

**Question 4: Why is `0.1 + 0.2 == 0.3` false?**

**Answer:** Floats are stored in the binary system with limited precision, and 0.1 has no exact binary form. For comparisons, use `math.isclose`, and for money `Decimal`.

**Real example:** a test checks that a similarity score is exactly 0.9. It works on one computer and fails on another, because the last digit is different. With a tolerance, it's stable.

---

**Short ones**

| Question | Answer |
|---|---|
| Is Python compiled or interpreted? | Both: it's translated into bytecode, and the interpreter runs that. Usually called interpreted |
| `sort()` or `sorted()`? | The first changes the list and returns `None`. The second returns a new list |
| `append` or `extend`? | One element, or all elements of another list |
| How do you reverse a string? | `text[::-1]` |
| Why a virtual environment? | So that the libraries of different projects don't get in each other's way |

---

## Quick self-check

1. What do `f"{0.5:.1%}"` and `f"{1234567.891:,.2f}"` give?
2. `a = [3, 1, 2]; b = a; b.sort()`. What is `a`?
3. Why do you use `math.ceil()` for token estimates?
4. What does `scores.sort()` return?
5. What's the difference between `10 / 4` and `10 // 4`?
6. What does `bool("False")` give?
7. You want to remove `.txt` from the end of a file name. Why not with `strip(".txt")`?

<details>
<summary>Answers</summary>

1. `50.0%` and `1,234,567.89`
2. `[1, 2, 3]`. `b = a` doesn't copy, both names belong to the same list.
3. Part of a token still counts as a whole one. Rounding down could break a limit.
4. `None`. It changes the list itself.
5. `2.5` and `2`.
6. `True`, because the text isn't empty.
7. `strip` removes single characters from both ends, not the word. `"text.txt".strip(".txt")` gives `"e"`. Use `removesuffix`.

</details>

**Next:** [Lesson 2: conditions, loops, dicts, tuples and sets](../02_control_flow/notes.md)
