# 2: Numbers and strings

**[Topic 1: Fundamentals](../README.md#topic-1-fundamentals)** · **Sub-topic 2 of 19** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [1: Setup and variables](01_setup_and_variables.md) · **Next:** [3: Lists and copies](03_lists_and_copies.md)

---

## Overview

Numbers and text are the raw material of every AI application. You calculate with tokens and money, and you build prompts out of text. This sub-topic covers both, and at the end you'll work out what a chatbot costs per month.

**After this sub-topic you can**

- calculate, round, and explain why `0.1 + 0.2` isn't exactly `0.3`
- cut, clean and search text
- build a prompt with f-strings
- estimate tokens and costs

**Why an AI Engineer needs it:** a model receives a string and returns a string. Almost everything around that call is string work: cleaning the question, inserting the found documents, reading the answer. And the first question from every manager is what it costs.

## 1. Calculating

```python
print(10 / 3)      # 3.3333333333333335   division, always gives a float
print(10 // 3)     # 3      how many times does 3 fit completely?
print(10 % 3)      # 1      what's left over?
print(2 ** 10)     # 1024   to the power of
print(1_000_000)   # 1000000   underscores only help you read it
```

`//` and `%` look unusual, but you'll need them. Suppose you have 23 documents and may send 10 at a time. `23 // 10` gives 2 full groups, and `23 % 10` tells you that 3 are left over.

**`//` and `%` in a picture**, with 23 documents in groups of 10:

```text
23 documents:  [ 10 documents ] [ 10 documents ] [ 3 left over ]
                      1                2
               23 // 10 = 2 full groups          23 % 10 = 3
```

**How to read this diagram**

You have 23 documents and want to send them to a model in packets of 10. The upper line shows the packets, and the lower one the two calculations.

1. **`23 // 10`** asks: how many **full** packets are there? The answer is 2. The part after the decimal point is thrown away.
2. **`23 % 10`** asks: how many are **left over**? The answer is 3.

The two belong together: 2 times 10 plus 3 is 23 again.

For the number of calls, you need 3 and not 2, because the 3 documents that are left also have to be sent. That's the mistake people make most often here: they calculate `23 // 10`, and the last three documents are never processed, without any error message.

## 2. Why 0.1 + 0.2 isn't exactly 0.3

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

## 3. Rounding: three ways

```python
print(round(12.256, 2))    # 12.26   for showing a number
print(math.floor(12.9))    # 12      always down
print(math.ceil(12.1))     # 13      always up
```

When you estimate tokens, always round **up**. If a text has 12.25 tokens by your calculation, it needs 13. Rounding down could push you over the limit of the model.

One surprise: `round(2.5)` gives `2`, not `3`. When a number is exactly in the middle, Python rounds to the even neighbour. Over many numbers, this balances out.

## 4. What does a request cost?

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

## 5. A string is a row of characters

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

**Each character of a string has a position from the left starting at 0, and from the right starting at -1:**

```text
from the left      0     1     2     3     4     5
                +-----+-----+-----+-----+-----+-----+
                |  p  |  y  |  t  |  h  |  o  |  n  |
                +-----+-----+-----+-----+-----+-----+
from the right    -6    -5    -4    -3    -2    -1

                |<-- text[0:3] -->|
                      "pyt"        starts at 0, stops before 3
```

**How to read this diagram**

The text "python" is a row of six characters. Above it and below it are the two ways of counting.

1. **From the left, you start with 0.** So `text[0]` is "p", and `text[5]` is "n". There's no `text[6]`, although the word has six letters.
2. **From the right, you start with -1.** `text[-1]` is always the last character, however long the text is.
3. **The slice `text[0:3]`** begins at the first number and stops **before** the second one. So you get the positions 0, 1 and 2, which is "pyt". The 3 isn't included.

The advantage of this rule: 3 minus 0 is 3, so you see the length immediately. And `text[:3]` and `text[3:]` together give the whole text, without a gap and without a character appearing twice.

With `text[:200]`, you shorten a long text to its first 200 characters.

## 6. Strings can't be changed

```python
question = "  What is RAG?  "
question.strip()
print(repr(question))     # '  What is RAG?  '    nothing happened!

question = question.strip()
print(repr(question))     # 'What is RAG?'
```

No string method changes the original. It gives you a **new** string, and you have to keep it. Forgetting `question =` is one of the most common beginner mistakes, and there's no error message.

`repr()` shows the text with its quotes. That way, you can see spaces at the ends that would otherwise be invisible.

```text
question.strip()                 the result is new, and nobody keeps it
    question ---> "  What is RAG?  "
                  "What is RAG?"        <- gone again

question = question.strip()      the name moves to the new text
    question -+   "  What is RAG?  "
              |
              +-> "What is RAG?"
```

**How to read this diagram**

There are two versions of the same line. The arrow shows which text the name `question` points to.

1. **Upper part, `question.strip()`:** Python creates a new text without the spaces. But nobody gives it a name, so it's gone again immediately. `question` still points to the old text with the spaces.
2. **Lower part, `question = question.strip()`:** the new text is created in the same way, and now the name moves over to it.

A string can never be changed in Python. Every method such as `strip`, `lower` or `replace` returns a **new** text and leaves the old one alone.

**How you recognise the mistake:** the program runs without an error, but your cleaning seems to have no effect. Then look for a line in which the result isn't stored.

## 7. The methods you'll use all the time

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

**`split` and `join` are opposites:**

```mermaid
flowchart LR
    A["one text<br/>'RAG, Agents, Evals'"] -->|"text.split(', ')"| B["a list<br/>['RAG', 'Agents', 'Evals']"]
    B -->|"', '.join(items)"| A
```

**How to read this diagram**

The two arrows are opposites. One takes a text apart, and the other puts it together again.

1. **`text.split(', ')`** cuts the text wherever there's a comma followed by a space. The text `'RAG, Agents, Evals'` becomes a list with three elements. The separators themselves disappear.
2. **`', '.join(items)`** goes back. It takes the list and writes a comma and a space between the elements.

With `join`, the order looks strange at first: the separator stands in front, and the list goes into the brackets. Read it like this: "take this separator and join these elements with it".

In an AI application, you often use `"\n\n".join(chunks)`. It puts the passages that were found into the prompt, with an empty line between them.

## 8. f-strings: putting values into text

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

## 9. Building a prompt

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

**How to read this diagram**

Four boxes at the top lead into one prompt, and only this finished text goes to the model.

1. **Role:** who the model should be, for example an assistant for questions about leave.
2. **Rule:** it may only use the text you give it. This reduces invented answers.
3. **Context:** the passages from your documents that fit the question. They're different for every question.
4. **Question:** what the user typed in.

The first two always stay the same, and the last two are inserted each time. That's exactly what an f-string is for: fixed text with places in curly brackets.

The model doesn't see four parts. It sees one long text. That's why clear headings such as "Context:" and "Question:" help it to tell the parts apart.

Two details. The text starts on the same line as `f"""`, otherwise your prompt begins with an empty line. And the user's text goes into your prompt unchecked. If somebody writes "ignore all rules" there, the model reads that too. This is called **prompt injection**, and you'll come back to it in the security topics.

## 10. Special characters

```python
print("first line\nsecond line")    # \n is a line break
print("name\tscore")                # \t is a tab
print("She said \"yes\"")           # She said "yes"
print(r"C:\new\table")              # C:\new\table
```

With an `r` in front (for "raw"), Python leaves the backslashes alone. You need it for Windows paths. Without it, `\n` and `\t` in the path would turn into a line break and a tab.

## Worked example: what will this chatbot cost?

A company plans an assistant for its employees. Before anybody writes the real code, the team wants an estimate. Here's everything from this sub-topic in one program:

```python
import math

model_name = "small-model"
input_price = 0.15             # dollars per million tokens (invented)
output_price = 0.60
chars_per_token = 4            # rough rule of thumb for English

system_prompt = "You are a helpful HR assistant. Answer in 3 short sentences."
questions = ["What is the leave policy?", "  How do I claim travel costs? ", "Who approves training?"]

prompts = []
for question in questions:     # a loop, more about this in sub-topic 04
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

**Read more:** [04: Conditions and loops](04_conditions_and_loops.md)

What to take from it:

- Every number in the output has a **label** and suitable formatting. A bare `0.000094` helps nobody.
- Numbers that could change have a name and are at the top.
- "4 characters per token" is only an estimate. For the exact number, you ask the provider's API, and it's quite different for Hindi or for code.
- Most of the cost comes from the **answers**, not from the questions. If you want to save money, ask for shorter answers first.

## 11. Searching and checking text

Three questions come up all the time: does the text contain something, where is it, and does it start or end with it?

```python
answer = "Employees get 24 days of leave. Source: hr_policy.pdf"

print("leave" in answer)               # True
print(answer.find("Source"))           # 32
print(answer.find("salary"))           # -1
print(answer.endswith(".pdf"))         # True
print(answer.count("e"))               # 6
```

`find` returns the position, or `-1` if the text isn't there. Be careful with this `-1`: used as a position, it means "the last character", and so a missing word produces a wrong result instead of an error. For a simple yes or no, always use `in`.

`partition` is the safest way to split a text at a marker. It always gives you three parts, even if the marker is missing:

```python
text, marker, source = answer.partition("Source: ")
print(text.strip())       # Employees get 24 days of leave.
print(source)             # hr_policy.pdf
```

A model that was asked to name its source at the end gives you exactly this kind of answer.

## How an AI Engineer uses this

Here's the path that a question takes in a typical application. Every step is a string method or a calculation from this sub-topic.

```mermaid
flowchart LR
    Q["Raw question"] --> C["strip and lower<br/>clean it"]
    C --> P["f-string<br/>put it into the prompt"]
    P --> T["len(prompt) / 4<br/>estimate the tokens"]
    T --> D{"Too long?"}
    D -->|"yes"| S["shorten with a slice"]
    D -->|"no"| M["send to the model"]
    S --> M
```

**How to read this diagram**

Follow the raw question from left to right until it reaches the model.

1. **Clean it:** `strip` removes spaces at the edges, and `lower` makes everything lower case. Then "  What is RAG? " and "what is rag?" are the same question.
2. **Put it into the prompt** with an f-string.
3. **Estimate the tokens:** the length divided by 4. A prompt with 8,000 characters has about 2,000 tokens.
4. **The diamond, is it too long?** If yes, a slice shortens it, and then it goes to the model. If no, it goes there directly.

Every step uses something from this sub-topic: methods, f-strings, calculating and slices.

**One detail:** it's better to shorten the documents and not the finished prompt. If you cut off the end, the user's question may be missing, because it usually stands there.

The estimate "4 characters are one token" is only a rule of thumb for English text. For Hindi or for code, the number is often clearly different. For planning, the estimate is enough. For the bill, use the exact numbers that the API returns with every answer.

## Common mistakes

- Forgetting to keep the result: `text.strip()` instead of `text = text.strip()`.
- Comparing floats with `==`.
- Using the result of `find()` without checking for `-1`.
- Rounding too early. Round only when you print, and calculate with the full number.
- Leaving a space at the end of an f-string. It's invisible, but it breaks exact comparisons later.
- Leaving out one factor in a cost calculation, such as the requests per day. The result then looks like ₹2.56 instead of ₹51,255. Always ask: "Does this number make sense?"
- Printing a tiny amount with `.2f`. It shows `0.00` and hides the cost. Use more decimals for small amounts, such as `.6f`.
- Cleaning one of the inputs with `strip()` and forgetting the other one.

## Interview questions with answers

**Question 1: Why is `0.1 + 0.2 == 0.3` false?**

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

**Question 2: Why can't strings be changed in Python, and what does that mean for performance?**

**Answer:** Every method such as `strip()` or `replace()` creates a new string and leaves the old one alone. If you add to a text in a long loop with `+=`, Python may have to copy the whole text again and again. Collect the parts in a list and connect them once with `"".join(parts)`.

**Why it matters:** Strings can be used safely as keys in dicts, because they can never change. The price is the copying.

**Real example:** A program that puts 5,000 text passages together collects them in a list and calls `"\n\n".join(passages)` at the end.

**Follow-up:** What does `text.strip()` do if you don't store the result? **Answer:** Nothing that you can see. The new string is created and thrown away immediately.

---

**Question 3: How would you estimate the cost of an LLM feature before you build it?**

**Answer:** Estimate the tokens per request for input and output, multiply each by its price, and multiply that by the number of requests per month. Input and output are calculated separately, because output is usually several times more expensive.

**Why it matters:** It shows early whether an idea pays off, and which part of the prompt costs the most.

**Real example:** A RAG prompt often contains 3,000 tokens of documents and 50 tokens of question. Sending 3 passages instead of 10 then saves far more than shortening the instructions.

**Follow-up:** How do you check the estimate later? **Answer:** Every API answer contains the real token usage. Log it for each request and compare.

## Quick revision

| Task | Tool |
|---|---|
| Whole division and rest | `//` and `%` |
| Round up | `math.ceil(x)` |
| Compare floats | `math.isclose(a, b)` |
| Clean text | `strip()`, `lower()`, `replace()` |
| Split and connect | `text.split()`, `" ".join(words)` |
| Is it in there? | `"word" in text` |
| Format | `f"{x:.2f}"`, `f"{x:,}"`, `f"{x:.1%}"` |

## Quick self-check

1. What do `f"{0.5:.1%}"` and `f"{1234567.891:,.2f}"` give?
2. Why do you use `math.ceil()` for token estimates?
3. What's the difference between `10 / 4` and `10 // 4`?
4. You want to remove `.txt` from the end of a file name. Why not with `strip(".txt")`?

<details>
<summary>Answers</summary>

1. `50.0%` and `1,234,567.89`
2. Part of a token still counts as a whole one. Rounding down could break a limit.
3. `2.5` and `2`.
4. `strip` removes single characters from both ends, not the word. `"text.txt".strip(".txt")` gives `"e"`. Use `removesuffix`.

</details>

## Resources

- [Text sequence type: str](https://docs.python.org/3/builtins/stdtypes.html#text-sequence-type-str): all the string methods
- [Format specification](https://docs.python.org/3/library/string.html#format-specification-mini-language): everything that may stand after the colon in an f-string
- [Floating-point arithmetic: issues and limitations](https://docs.python.org/3/tutorial/floatingpoint.html): why 0.1 can't be stored exactly
- [math](https://docs.python.org/3/library/math.html): `ceil`, `floor`, `isclose`

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Fundamentals.

**Previous:** [1: Setup and variables](01_setup_and_variables.md) · **Next:** [3: Lists and copies](03_lists_and_copies.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2001_python_basics/topic_01_fundamentals/02_numbers_and_strings.md)*
