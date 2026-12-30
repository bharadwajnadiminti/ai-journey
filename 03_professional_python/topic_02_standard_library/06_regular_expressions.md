# 6: Regular expressions

**[Topic 2: Standard library](../README.md#topic-2-standard-library)** · **Sub-topic 6 of 18** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [5: collections, itertools and functools](05_collections_itertools_functools.md) · **Next:** [7: Dates and time zones](07_dates_and_time_zones.md)

---

## Overview

A **regular expression**, or regex for short, describes a pattern in text: "four digits, a hyphen, two digits". With it, you find, check and replace things whose exact content you don't know.

**After this sub-topic you can**

- read and write simple patterns
- choose between `search`, `fullmatch`, `findall` and `sub`
- take parts out of a text with groups
- remove personal data before a text goes to a model

**Why an AI Engineer needs it:** text from PDF files is full of page numbers, double spaces and words cut in two. Logs have to be read by programs. And before customer messages go to a model, phone numbers and e-mail addresses have to come out.

## 1. What they're for

You want to find all the e-mail addresses in a text, so that you can remove them before the text goes to a model. With `"@" in text`, you only find out **that** there's one. You need a way to describe **what an address looks like**. A regular expression (**regex**) is such a pattern.

```python
import re

text = "Write to asha@example.com or to hr-team@example.org."
print(re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]*\w", text))
# ['asha@example.com', 'hr-team@example.org']
```

It looks like random characters. So let's build it up slowly. The `r` in front of the quotes is important: Python then leaves the backslashes alone ([Numbers and strings](../../01_python_basics/topic_01_fundamentals/02_numbers_and_strings.md)).

## 2. The building blocks

**What kind of character?**

| Pattern | Matches |
|---|---|
| `a` | Exactly the letter a |
| `.` | Any character, except for a line break |
| `\d` | A digit |
| `\w` | A letter, a digit or `_` |
| `\s` | White space: space, tab, line break |
| `[abc]` | One of these characters |
| `[^abc]` | Any character except for these |
| `\.` | A real dot |

**How often?**

| Pattern | Meaning |
|---|---|
| `+` | Once or more |
| `*` | Any number, also zero |
| `?` | Zero times or once |
| `{4}` | Exactly 4 times |
| `{2,4}` | 2 to 4 times |

**Where?**

| Pattern | Meaning |
|---|---|
| `^` | At the start |
| `$` | At the end |
| `\b` | At the edge of a word |

Now read the pattern for the e-mail address again:

```mermaid
flowchart LR
    A["Name<br/>letters, digits, dots,<br/>at least one"] --> B["the @ sign"] --> C["Name of the domain<br/>letters, digits, hyphens"] --> D["a real dot"] --> E["The ending<br/>its last character<br/>is not a dot"]
```

**How to read this diagram**

This is an email address, taken apart from left to right. Each box is one part that the pattern has to describe.

1. **The name:** letters, digits and dots, at least one of them.
2. **The @ sign:** exactly this character.
3. **The name of the domain:** letters, digits and hyphens.
4. **A real dot.** In a pattern, a dot normally means "any character". So here you have to write `\.`.
5. **The ending:** `com` or `co.in`. Its last character mustn't be a dot, so that the full stop at the end of a sentence isn't included.

Always proceed like this with a pattern: first describe in words what comes one after the other, and only then translate it, part by part. A finished pattern looks frightening. The five parts by themselves don't.

| Part of the pattern | Stands for | In `asha@example.com` |
|---|---|---|
| `[\w.+-]+` | The name | `asha` |
| `@` | The sign itself | `@` |
| `[\w-]+` | Name of the domain | `example` |
| `\.` | A real dot | `.` |
| `[\w.-]*\w` | The ending | `com` |

**Each part of the pattern stands for one part of the e-mail address:**

```text
text        asha          @          example       .          com
             |            |             |          |           |
pattern   [\w.+-]+        @          [\w-]+        \.      [\w.-]*\w
             |            |             |          |           |
meaning   the name     the sign    the domain   a real dot  the ending
```

**How to read this diagram**

The upper line is an example text, the middle one is the pattern, and the lower one is its meaning. Read it column by column.

1. **`asha` and `[\w.+-]+`:** in the square brackets are the allowed characters, and the `+` after them means "one or more". `\w` stands for letters, digits and the underscore.
2. **`@` and `@`:** stands for itself.
3. **`example` and `[\w-]+`:** like the first one, but only with the hyphen as an extra.
4. **`.` and `\.`:** the backslash makes it a real dot.
5. **`com` and `[\w.-]*\w`:** any number of characters, and at the end one that isn't a dot or a hyphen.

If you put the five parts together without gaps, you have the finished pattern. When you have to understand someone else's, do it the other way round: divide it into parts and write an example below each one.

## 3. The functions

```python
log = "2026-12-22 ERROR model=large took 3400 ms"

print(bool(re.search(r"ERROR", log)))             # True      anywhere in the text?
print(re.findall(r"\d+", log))                    # ['2026', '12', '22', '3400']
print(re.sub(r"\d+ ms", "X ms", log))             # 2026-12-22 ERROR model=large took X ms
print(re.split(r"[,;]\s*", "rag, agents;evals"))  # ['rag', 'agents', 'evals']
print(re.fullmatch(r"\d{6}", "560001") is not None)   # True   the whole text must match
```

`search` returns a match object or `None`. So always check first whether something was found.

There's also `re.match`, which only looks at the **start** of the text. For checking an input, use `fullmatch`, because with `match`, `"560001abc"` would also be accepted.

## 4. Groups: getting parts out

With round brackets, you mark the parts you're interested in. Give them names, and the code explains itself:

```python
pattern = re.compile(r"(?P<date>\d{4}-\d{2}-\d{2}) (?P<level>\w+) model=(?P<model>\w+) took (?P<ms>\d+) ms")

match = pattern.search(log)
if match:
    print(match["level"], match["model"], int(match["ms"]))    # ERROR large 3400
    print(match.groupdict())
# {'date': '2026-12-22', 'level': 'ERROR', 'model': 'large', 'ms': '3400'}
```

`re.compile` prepares the pattern once. It's worthwhile when you use it many times, and it gives the pattern a name.

```mermaid
flowchart TD
    Q["What do you need?"] --> A["does it appear<br/>anywhere?"] --> A1["re.search"]
    Q --> B["does the WHOLE text<br/>have this form?"] --> B1["re.fullmatch"]
    Q --> C["all the matches"] --> C1["re.findall or re.finditer"]
    Q --> D["replace"] --> D1["re.sub"]
    Q --> E["cut at a pattern"] --> E1["re.split"]
```

**How to read this diagram**

Start on the left with what you need, and to the right of it you'll find the right function.

1. **Does it appear anywhere?** `re.search`. Example: does the log line contain an error number?
2. **Does the whole text have this form?** `re.fullmatch`. Example: is the input an order number and nothing else?
3. **All the matches:** `re.findall` for a finished list, `re.finditer` if you also need the positions.
4. **Replace:** `re.sub`. Example: replace all email addresses with `[EMAIL]` before a text goes to the model.
5. **Cut:** `re.split`. Example: divide a document at its headings.

**The usual mistake** is `re.match`. It only checks the **beginning** of the text. For checking input, that's not enough, because `12345abc` would also pass. Take `fullmatch` for that.

## 5. Greedy or not?

A model often puts its JSON between other text. You want to get it out:

```python
answer = 'Here: <a>first</a> and <a>second</a>'
print(re.findall(r"<a>(.*)</a>", answer))     # ['first</a> and <a>second']
print(re.findall(r"<a>(.*?)</a>", answer))    # ['first', 'second']
```

`.*` is **greedy**: it takes as much as possible, right up to the last `</a>`. With a `?` behind it, it takes as little as possible.

If the text goes over several lines, you need `re.DOTALL` as well. Otherwise, the dot stops at the end of the line:

```python
fence = "`" * 3
reply = f"Sure!\n{fence}json\n{{\"score\": 4,\n \"reason\": \"short\"}}\n{fence}\nAnything else?"
match = re.search(fence + r"(?:json)?\s*(.*?)" + fence, reply, re.DOTALL)
print(match[1].strip())
# {"score": 4,
#  "reason": "short"}
```

`(?:...)` is a group that isn't kept. Structured output is the better way to get JSON ([09: Pydantic](../topic_03_testing_and_design/09_pydantic.md)), but you'll still see this pattern in many projects.

```text
text:       <a>one</a> and <a>two</a>

<a>.*</a>   |-----------------------|       greedy: up to the LAST </a>
<a>.*?</a>  |--------|     |--------|       with ?: up to the NEXT </a>
```

**How to read this diagram**

The text contains two short parts, each between `<a>` and `</a>`. The dashes show what each of the two patterns takes.

1. **`<a>.*</a>` is greedy.** The `.*` takes as much as it can. So it doesn't stop at the first `</a>`, but goes on to the very last one. The result is a single long match, with everything in between.
2. **`<a>.*?</a>` with a question mark** takes as little as possible. It stops at the next `</a>`. The result is two short matches, `one` and `two`.

In practice, you nearly always want the second one. A typical case: you've asked the model to put its answer between two marks, and it writes two of them. With the greedy version, you'd get everything from the first mark to the last, including the text in between.

## 6. Building a pattern in small steps

Nobody writes a long pattern correctly at the first attempt. Start with one part, test it, and add the next one. Suppose you want to read lines like this:

```python
import re

line = "2026-03-01 14:05:09 ERROR [search] timeout after 30s"

print(re.search(r"\d{4}-\d{2}-\d{2}", line).group())           # 2026-03-01
print(re.search(r"\b(INFO|WARNING|ERROR)\b", line).group())    # ERROR
print(re.search(r"\[(\w+)\]", line).group(1))                  # search
```

Each part works on its own. Now put them together. With `re.VERBOSE`, a pattern may be spread over several lines and have comments. Spaces in the pattern are then ignored:

```python
LOG_LINE = re.compile(
    r"""
    (?P<day>\d{4}-\d{2}-\d{2}) \s     # 2026-03-01
    (?P<time>[\d:]+)           \s     # 14:05:09
    (?P<level>[A-Z]+)          \s     # ERROR
    \[(?P<part>\w+)\]          \s     # [search]
    (?P<message>.*)                   # the rest
    """,
    re.VERBOSE,
)

match = LOG_LINE.fullmatch(line)
print(match["level"], "|", match["part"], "|", match["message"])
# ERROR | search | timeout after 30s
```

`(?P<name>...)` gives a group a name. `match["level"]` can still be understood in half a year, `match.group(3)` can't.

## 7. Flags: small switches

| Flag | Effect |
|---|---|
| `re.IGNORECASE` | Upper and lower case make no difference |
| `re.MULTILINE` | `^` and `$` apply to every line and not only to the whole text |
| `re.DOTALL` | The dot also matches line breaks |
| `re.VERBOSE` | Spaces and comments in the pattern are allowed |

```python
text = "Note: first\nnote: second"
print(re.findall(r"^note: (\w+)", text, re.IGNORECASE | re.MULTILINE))    # ['first', 'second']
```

## 8. Removing personal data before the call

```python
RULES = [
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]*\w")),
    ("PHONE", re.compile(r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")),
]

def redact(text):
    for label, rule in RULES:
        text = rule.sub(f"[{label}]", text)
    return text

print(redact("Call +91 98765 43210 or write to asha@example.com."))
# Call [PHONE] or write to [EMAIL].
```

`(?<!\d)` and `(?!\d)` mean "no digit before it" and "no digit after it". So the rule doesn't cut ten digits out of a longer number.

Keep the limits in mind. A regex finds things with a fixed form, such as phone numbers. It doesn't find names or addresses. For that, there are special tools such as Microsoft Presidio, or a service such as Bedrock Guardrails.

## 9. When not to use it

- For simple things: `text.startswith("Error")` is clearer and faster.
- For HTML and JSON: use a proper parser (`BeautifulSoup`, `json`).
- Careful with nested repetition such as `(a+)+$`. With certain texts, the search takes practically forever. If the text comes from a user, somebody can block your server with this. It's called **ReDoS**.

You can try out patterns on [regex101.com](https://regex101.com). Choose "Python" there, and don't paste any confidential data.

## How an AI Engineer uses this

Text that comes out of a PDF looks terrible, and a search over such text finds less. This cleaning step is in almost every RAG project:

```python
def clean_pdf_text(text: str) -> str:
    text = re.sub(r"-\n(?=[a-z])", "", text)                 # join words cut at the end of a line
    text = re.sub(r"^\s*Page \d+ of \d+\s*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"(?<!\n)\n(?!\n)", " ", text)             # single line breaks become spaces
    text = re.sub(r"[ \t]+", " ", text)                      # several spaces become one
    text = re.sub(r"\n{2,}", "\n\n", text)                   # keep paragraphs
    return text.strip()

raw = "Employees get 24 days of an-\nnual leave   per year.\n\nPage 3 of 12\n\nUnused days expire."
print(clean_pdf_text(raw))
# Employees get 24 days of annual leave per year.
#
# Unused days expire.
```

New in it are the parts that only look without using anything up: `(?=...)` means "followed by", and `(?<!...)` means "not preceded by". So a single line break is one that has no other line break before or after it.

Always test such a function with real pages. A rule that repairs ten documents can damage the eleventh. "well-\nknown" becomes "wellknown", for example.

## Common mistakes

- Forgetting the `r` in front of a pattern.
- Using `.` when you mean a real dot.
- `.*` where `.*?` is needed.
- `match` instead of `fullmatch` when checking an input.
- Not checking the result of `re.search`. If nothing was found, it's `None`, and `.group()` gives an `AttributeError`.
- Reading HTML or JSON with a regex. There are proper tools for both.

## Interview questions with answers

**Question 1: What's the difference between greedy and lazy in a regex?**

**Answer:** `.*` takes as many characters as possible, `.*?` as few as possible. When pulling out parts between two markers, you nearly always need the lazy version.

**Follow-up:** When would you not use a regex to extract JSON from the answer of a model?

**Answer:** Whenever the API supports structured output. A regex breaks as soon as the model changes its way of writing. And after extracting it, I'd check the result with Pydantic in any case.

---

**Question 2: What's the difference between `search`, `match` and `fullmatch`?**

**Answer:** `search` finds the pattern anywhere in the text. `match` only looks at the beginning. `fullmatch` requires the whole text to fit.

**Why it matters:** For checking input, only `fullmatch` is safe. With `match`, `"1234; DROP TABLE users"` would pass as a four-digit number.

**Real example:** A document ID from a request is checked with `re.fullmatch(r"doc_\d+", value)` before it's used in a file path.

**Follow-up:** What does `$` do in comparison? **Answer:** It also matches before a line break at the very end. That's why `fullmatch` is the safer choice.

---

**Question 3: How do you remove personal data before a text goes to a model, and what are the limits?**

**Answer:** Things with a fixed form, such as e-mail addresses, phone numbers and card numbers, can be replaced with patterns. For names and addresses, that doesn't work. For these, you need a model that recognises such entities, or a service made for it.

**Why it matters:** What isn't sent can't be stored or passed on by anybody. But whoever believes that a regex finds everything is wrong.

**Real example:** A support tool replaces phone numbers with `[PHONE]`. The sentence "I'm Ravi's mother" contains personal information and goes through unchanged.

**Follow-up:** Replace or delete? **Answer:** Replace with a placeholder. The model then still understands that there was a phone number.

## Quick revision

| Pattern | Matches |
|---|---|
| `\d+` | One or more digits |
| `\w+` | A word |
| `\s*` | Any amount of white space |
| `[A-Z]{5}` | Five capital letters |
| `\b` | Edge of a word |
| `(...)`, `(?P<name>...)` | A group, a group with a name |
| `.*?` | As little as possible |

Always write patterns as `r"..."`. Check input with `fullmatch`.

## Quick self-check

1. What does the pattern `\d{4}-\d{2}` match?
2. What does `re.search` return if it finds nothing?
3. How do you access a group called `level` in the match `m`?
4. What does `re.findall(r"\d+", "a1b22")` give?

<details>
<summary>Answers</summary>

1. Four digits, a hyphen, two digits, such as `2026-12`.
2. `None`. So check it before you use the match.
3. `m["level"]` or `m.group("level")`
4. `['1', '22']`, as text and not as numbers.

</details>

## Resources

- [Regular expression HOWTO](https://docs.python.org/3/howto/regex.html): a gentle official introduction
- [re](https://docs.python.org/3/library/re.html): the reference with all the signs
- [regex101](https://regex101.com/): try out patterns in the browser with an explanation of every part. Choose "Python", and don't paste any confidential data

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Standard library.

**Previous:** [5: collections, itertools and functools](05_collections_itertools_functools.md) · **Next:** [7: Dates and time zones](07_dates_and_time_zones.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_02_standard_library/06_regular_expressions.md)*
