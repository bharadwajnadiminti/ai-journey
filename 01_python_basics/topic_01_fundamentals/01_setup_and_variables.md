# 1: Setup and variables

**[Topic 1: Fundamentals](../README.md#topic-1-fundamentals)** · **Sub-topic 1 of 19** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Next:** [2: Numbers and strings](02_numbers_and_strings.md)

---

## Overview

This sub-topic gets Python running on your computer and explains the first building block: a **variable**, which is a name for a value. Everything later, from a prompt to an agent, is built from variables that hold text, numbers and yes/no values.

**After this sub-topic you can**

- explain what happens when you run a `.py` file
- create a virtual environment and know when it's switched on
- store values in variables, check their type and convert between types
- show results on the screen and read input from a person

**Why an AI Engineer needs it:** the settings of every model call are variables. The model name is text, the temperature is a decimal number, the maximum number of tokens is a whole number, and "stream the answer: yes or no" is a boolean. If one of them has the wrong type, the API refuses the request.

Type the examples yourself and run them. Change a value and guess the result before you press Enter. When your guess is wrong, you've found something worth learning.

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

**How to read this diagram**

This is a complete chatbot in one picture. In brackets is the Python data type of each part. Start at the top left.

1. **The question** is a string.
2. **The prompt** is a longer string, joined together from several texts.
3. **The settings** are a string (the model name), a float (the temperature) and an int (the maximum number of tokens).
4. **The model** gets the prompt and the settings and returns the answer, again a string.
5. **The chat history** is a list. The answer is added to it, and the arrow goes back to the prompt. That's how the bot knows at the next question what was said before.

String, float, int, list: those are the basic data types of Python, and you'll meet them in the first three sub-topics. So even though the examples are small, you're already learning the parts that a chatbot is made of.

## 1. What happens when you run a Python file

You write text in a file such as `ex1.py`. Your computer can't do anything with this text by itself. The **Python interpreter** is the program that reads the file and carries it out, line by line, from top to bottom.

```mermaid
flowchart LR
    F["ex1.py<br/>your text"] --> I["Python translates it<br/>into bytecode"]
    I --> V["Python runs the bytecode<br/>line by line"]
    V --> O["Output in the terminal"]
```

**How to read this diagram**

You type `python ex1.py` and press Enter. Read from left to right what happens then.

1. **Your file is only text.** The computer can't run it directly.
2. **Python translates it into bytecode.** At this point, it also checks the spelling. If a bracket or a colon is missing, you get a `SyntaxError`, and not a single line has run yet.
3. **Python runs the bytecode line by line,** from top to bottom. A mistake such as dividing by zero only shows up when this line is reached. Everything before it has already been done.
4. **The output appears in the terminal.**

So there are two kinds of errors. A `SyntaxError` comes before the start, and all the others come while the program is running.

**Bytecode** is an in-between form that Python can read faster than your text. You never have to touch it. It explains the `__pycache__` folders that appear next to your files: Python stores the bytecode of imported files there, so that the next start is faster.

Because Python goes from top to bottom, the order matters. You can only use something after it has been created.

## 2. Installing Python

You need Python 3.13 or newer. The code in these notes was run with 3.13.

**On Windows:**

1. Download Python from [python.org](https://www.python.org/downloads/windows/) and install it. Tick **"Add python.exe to PATH"** in the first window. PATH is the list of folders in which Windows looks for programs. Without the tick, the terminal answers that it doesn't know `python`.
2. Open the program **PowerShell** and check it with `py --version`.

**On a Mac:**

1. Download Python from [python.org](https://www.python.org/downloads/macos/) and install it. A Mac may already have a Python of its own, but it's often too old.
2. Open the program **Terminal** and check it with `python3 --version`.

**On Linux:**

1. Python is usually there already. Check it with `python3 --version`.
2. On Ubuntu and Debian, the part for virtual environments has to be installed separately, with `sudo apt install python3-venv`.

**On all three:** install [VS Code](https://code.visualstudio.com/) and its **Python** extension by Microsoft. It's the program in which you write your code. It also has a terminal built in, under **Terminal > New Terminal**.

## 3. The virtual environment

Your first project needs version 1 of a library, your second one needs version 2. If both share one installation, one of them breaks. That's why each project gets its own private folder with its own libraries. This folder is a **virtual environment**, and it's usually called `.venv`.

You need three commands. Type them in the folder of your project:

| What you want | Windows (PowerShell) | Mac and Linux |
|---|---|---|
| Create it, once for each project | `py -3.13 -m venv .venv` | `python3 -m venv .venv` |
| Switch it on, in every new terminal | `.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |
| Switch it off | `deactivate` | `deactivate` |

When it's on, the line in your terminal starts with `(.venv)`. Always look for this before you install something with `pip`. From then on, the command is simply `python` on every system.

If PowerShell refuses to run the activation script, allow it once with `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

VS Code has to know about it as well: press Ctrl+Shift+P (Cmd+Shift+P on a Mac), choose "Python: Select Interpreter", and pick the one inside `.venv`. If a library is installed and VS Code still underlines the import, this setting is almost always the reason.

**What it looks like on your disk:** each project has its own libraries, and they never meet.

```mermaid
flowchart TB
    PY["Python 3.13 on your computer"] --> A
    PY --> B
    subgraph A["project_chatbot"]
        A1[".venv<br/>library X, version 1"] --> A2["app.py uses version 1"]
    end
    subgraph B["project_rag"]
        B1[".venv<br/>library X, version 2"] --> B2["app.py uses version 2"]
    end
```

**How to read this diagram**

At the top is the Python that's installed on your computer. Below it are two projects, each with its own `.venv`.

1. **`project_chatbot`** needs version 1 of library X. It's in the `.venv` of this project, and `app.py` uses exactly this one.
2. **`project_rag`** needs version 2 of the same library. It's in the other `.venv`.

Both projects work at the same time, because they don't share their libraries. Without virtual environments, there'd be only one place for X. If you installed version 2 for the new project, the old one could stop working, although you didn't change a line in it.

**In practice:** one `.venv` for each project. If a library seems to be missing although you installed it, look at which environment is active in the terminal.

## 4. Three ways to run Python

You'll see all three in a normal working day, and each has its purpose.

| Way | How to start it | When you use it |
|---|---|---|
| A file | `python ex1.py` | Everything you want to keep: exercises, projects, tests |
| The interactive shell | `python`, then type line by line, `exit()` to leave | Trying out one line quickly: "what does this method return?" |
| A notebook | An `.ipynb` file in VS Code, cell by cell | Exploring data and trying out prompts, when you want to see results in between |

Notebooks are common in data analysis and in tutorials. They're fine for exploring, but the code of an application goes into `.py` files. The reason is that notebook cells can be run in any order. A notebook may work only because you ran a cell an hour ago that you've since deleted. A file always runs from top to bottom, so it works the same on a server as on your computer.

One difference surprises beginners. The shell shows the value of a line by itself, but a file doesn't. In a file, you need `print()` to see anything.

## 5. A variable is a name for a value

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

`small-model` isn't a real model. In these first topics, model names are only text to practise with, also `gpt-4o-mini`, which is an old model. The real names and your first real call come in [Calling LLM APIs](../../06_llm_engineering/topic_01_llm_foundations/02_calling_llm_apis.md).

## 6. The four basic types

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

## 7. The type belongs to the value, not to the name

```python
value = 5
value = "five"      # allowed
print(value)        # five
```

This is called **dynamic typing**. It's convenient, but mistakes are only noticed when the line runs. That's why larger projects add **type hints**, which you'll learn about in [06: Functions and arguments](../topic_02_functions_and_modules/06_functions_and_arguments.md) and [Type hints](../../03_professional_python/topic_01_advanced_python/04_type_hints.md).

**In a picture:** the name is a label. It can be moved to another value, and the type stays with the value.

```text
value = 5            value = "five"

value ---> 5         value -+     5        (nobody needs it any more)
          (int)             |
                            +--> "five"
                                 (str)
```

**How to read this diagram**

On the left is the state after `value = 5`, and on the right after `value = "five"`.

1. **On the left,** the name `value` points to the number 5. The type `int` belongs to the 5, not to the name.
2. **On the right,** the name now points to the text "five", which has the type `str`. The 5 is no longer needed by anybody, and Python removes it from memory.

So a name is only a label that you can stick on something else at any time. In other languages, you have to fix the type of a variable in advance. Python doesn't do that.

It's convenient, but it's also a source of mistakes. If `value` was a number at the top and is a text further down, `value + 1` suddenly fails. So use a new name if the content becomes something different.

## 8. Converting between types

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

```mermaid
flowchart LR
    T["Text that arrives<br/>'500', '0.7', 'true'"] --> Q{"What should it be?"}
    Q -->|"whole number"| I["int(text)"]
    Q -->|"decimal number"| F["float(text)"]
    Q -->|"yes or no"| B["text.lower() == 'true'<br/>never bool(text)"]
```

**How to read this diagram**

Everything that comes from outside arrives as text: input from the keyboard, environment variables, web forms. Then ask what it should be.

1. **A whole number:** `int("500")` gives 500. You can then calculate with it.
2. **A decimal number:** `float("0.7")` gives 0.7. `int("0.7")` would be an error.
3. **Yes or no:** compare the text, so `text.lower() == "true"`. This gives you a real `True` or `False`.

**Never `bool(text)` for the third case.** `bool("false")` is `True`, because every text that isn't empty counts as true. So a setting `DEBUG=false` would switch the debug mode on, and in the worst case this stays unnoticed on a server.

If you forget to convert, `"500" + 1` gives you a `TypeError`. That's the harmless case, because you see it immediately.

## 9. Giving good names

- Lower case with underscores: `user_question`, `max_tokens`. This is called `snake_case`.
- The name says what's inside. `x` and `data2` don't tell you anything next week.
- Names for yes/no values read like a question: `is_streaming`, `has_context`.
- A name can't start with a digit and can't contain spaces.
- Don't use names that Python already uses, such as `list`, `str`, `sum` or `type`. Python allows it, but afterwards the original no longer works.

## 10. Output and input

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

If someone types `abc` for the age, the program stops with a `ValueError`. In [10: Exceptions](../topic_03_data_and_errors/10_exceptions.md), you'll learn to catch this.

## 11. Comments: explain why, not what

Everything after a `#` is ignored by Python. It's a note for people.

```python
# Bad: repeats the code
max_tokens = 500          # set max_tokens to 500

# Good: gives the reason
max_tokens = 500          # answers above this length were cut off in the chat window
print(max_tokens)         # 500
```

The code already says **what** happens. A good comment says **why** it's done this way, because in three months nobody will remember that, including you.

## How an AI Engineer uses this

Before you call a model, you collect the settings in one place at the top of the file. This is what the beginning of a real script looks like:

```python
MODEL_NAME = "small-model"
TEMPERATURE = 0.2            # low: we want the same answer for the same question
MAX_TOKENS = 500
STREAM = False

print(f"Calling {MODEL_NAME} (temperature={TEMPERATURE}, max_tokens={MAX_TOKENS})")
# Calling small-model (temperature=0.2, max_tokens=500)
```

The names are in capital letters because these values don't change while the program runs. When you want to test another model, you change exactly one line. In sub-topic [18: Environments, uv and logging](../topic_05_environments_and_debugging/18_environments_uv_logging.md), these settings move out of the code into environment variables, but the idea stays the same.

Types matter here as well. Settings that come from a file or from the environment are always **text**. `"0.2"` isn't `0.2`, and `bool("False")` is `True`. So the first thing a program does with such values is convert them.

## Common mistakes

- Calculating with text: `"5" * 3` is `"555"`.
- Using `list` or `sum` as a variable name.
- Installing a library while `.venv` is switched off.
- Expecting a `.py` file to show a value without `print()`. Only the interactive shell does that.
- Converting settings with `bool(text)`. Every text that isn't empty counts as `True`, even `"False"`.
- Forgetting that `input()` always gives you text, even if the person types a number.
- Writing `temperature = 0.70` and expecting `0.70` in the output. A number doesn't remember how you wrote it. Formatting happens when printing: `f"{temperature:.2f}"`.
- Printing bare numbers without a label. A week later, nobody knows what `51255.0` was.

## Interview questions with answers

**Question 1: What does it mean that Python is dynamically typed?**

**Answer:** The type belongs to the value and not to the variable name. The same name can first hold a number and later a text. Python checks whether an operation fits only when the line runs.

**Why it matters:** You notice type mistakes late, sometimes only in production. That's why larger projects use type hints and a checker such as mypy, and validate data from outside with Pydantic.

**Real example:** A setting `MAX_TOKENS=500` is read from the environment and is therefore the text `"500"`. The code works until the first comparison `tokens > max_tokens`, which raises a `TypeError`. Converting it right at the start with `int(...)` prevents this.

**Follow-up:** Is Python also strongly typed? **Answer:** Yes. It doesn't silently convert between text and numbers. `"5" + 3` is an error, while some other languages would give `"53"`.

---

**Question 2: Why does every project need its own virtual environment?**

**Answer:** So that each project has its own versions of its libraries. Installing or updating something for one project can't break another one.

**Why it matters:** AI libraries change quickly. An update can rename functions, and then code that worked yesterday stops working.

**Real example:** One project needs version 1 of a library and a new one needs version 2. With one shared installation, only one of them can work. With two `.venv` folders, both do.

**Follow-up:** Do you put `.venv` into Git? **Answer:** No. It's large, and it only fits your operating system. You commit the list of libraries, and everybody creates their own environment from it.

---

**Question 3: Is Python compiled or interpreted?**

**Answer:** Both, in a way. Python first translates your file into bytecode, which is a simpler form, and then the interpreter runs this bytecode step by step.

**Why it matters:** It explains why Python is slower than C for calculations in loops, and why libraries such as NumPy move these loops into C code.

**Real example:** You may have seen `__pycache__` folders. They contain the bytecode of imported modules, so that Python doesn't have to translate them again next time.

**Follow-up:** Should `__pycache__` be committed? **Answer:** No, it's created automatically. It belongs in `.gitignore`.

## Quick revision

| Idea | Remember |
|---|---|
| Variable | A name for a value. `=` gives the name, it doesn't compare |
| Basic types | `str`, `int`, `float`, `bool`, and `None` for "nothing" |
| Conversion | `int("5")`, `float("0.2")`, `str(5)`. Input and settings arrive as text |
| `.venv` | One per project, switched on before every `pip install` |
| Naming | `max_tokens` for variables, `MAX_TOKENS` for fixed settings |

## Quick self-check

1. What does `bool("False")` give?
2. What does `type(input("Age: "))` give if somebody types 30?
3. How do you see that your virtual environment is switched on?
4. What's the difference between running a line in the shell and in a file?

<details>
<summary>Answers</summary>

1. `True`, because the text isn't empty.
2. `<class 'str'>`. Input is always text.
3. The line in the terminal starts with `(.venv)`.
4. The shell shows the value by itself. In a file, you need `print()`.

</details>

## Resources

- [Using Python on Windows](https://docs.python.org/3/using/windows.html): the official installation guide
- [An informal introduction to Python](https://docs.python.org/3/tutorial/introduction.html): numbers, text and variables in the official tutorial
- [venv: virtual environments](https://docs.python.org/3/library/venv.html): what the folder contains and how it's created
- [PEP 8](https://peps.python.org/pep-0008/): the style guide for names and layout that all Python teams know

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Fundamentals.

**Next:** [2: Numbers and strings](02_numbers_and_strings.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_01_fundamentals/01_setup_and_variables.md)*
