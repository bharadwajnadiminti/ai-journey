# Lesson 10: Python's built-in tools: collections, itertools, functools, regular expressions, dates

**Exercises:** at the end of this page.

**How to study this one:** three sittings.
- Sitting 1: Part A (collections, itertools, functools), then exercises 1 and 2.
- Sitting 2: Part B (regular expressions), then exercise 3.
- Sitting 3: Part C (dates and times), then exercises 4 and 5.

---

## Quiz on earlier lessons (answer before reading on)

1. How do you count words with a normal dict?
2. What does `enumerate` do?
3. What's the difference between an iterable and an iterator?

<details>
<summary>Answers</summary>

1. `counts[word] = counts.get(word, 0) + 1`
2. It delivers the position as well as the element.
3. An iterable can hand out an iterator. The iterator remembers the position and is used up after one round.

</details>

---

## The big picture

Python comes with a large set of finished tools, the **standard library**. You don't have to install anything. Three areas are needed in nearly every AI project:

```mermaid
flowchart LR
    R["Raw text from<br/>PDFs and logs"] -->|"regular expressions<br/>find and clean"| C["Clean text"]
    C -->|"collections, itertools<br/>count, group, batch"| S["Structured data"]
    D["Timestamps from<br/>different countries"] -->|"datetime, zoneinfo"| S
    S --> A["Search index, report,<br/>evaluation"]
```

It's worth knowing these tools for a second reason: in a coding interview, `Counter` or `deque` saves you ten lines and shows that you know the language.

---

# Part A: collections, itertools, functools

## A1. Counter: counting things

```python
from collections import Counter

topics = ["billing", "login", "billing", "delivery", "billing", "login"]
counts = Counter(topics)

print(counts)                    # Counter({'billing': 3, 'login': 2, 'delivery': 1})
print(counts.most_common(2))     # [('billing', 3), ('login', 2)]
print(counts["refund"])          # 0      no KeyError!
print(counts.total())            # 6
```

A `Counter` is a dict that's specialised in counting. You can also add new values with `counts.update(more_topics)`, and calculate with counters:

```python
yesterday = Counter(billing=3, login=2)
today = Counter(billing=5, login=1)
print(today - yesterday)         # Counter({'billing': 2})   only what has increased
```

An AI Engineer uses this to see what users ask about most, which errors appear most often, or which words two texts have in common.

## A2. defaultdict: a dict that creates missing values

In Lesson 2, you grouped with `setdefault`. This is clearer:

```python
from collections import defaultdict

chunks = [("hr.pdf", "leave"), ("it.pdf", "vpn"), ("hr.pdf", "notice period")]
by_file = defaultdict(list)
for file, text in chunks:
    by_file[file].append(text)

print(dict(by_file))     # {'hr.pdf': ['leave', 'notice period'], 'it.pdf': ['vpn']}
```

If you access a key that doesn't exist, `defaultdict` calls the function you gave it (here `list`) and stores the result. With `int`, you get 0, which is good for counting.

The catch: merely **looking** creates the key.

```python
if by_file["unknown.pdf"]:
    pass
print(len(by_file))      # 3     there's an extra entry now
```

So use `if "unknown.pdf" in by_file` for checking.

## A3. deque: adding and removing at both ends

A chatbot should only remember the last few messages:

```python
from collections import deque

history = deque(maxlen=3)
for text in ["one", "two", "three", "four"]:
    history.append(text)
print(list(history))     # ['two', 'three', 'four']
```

With `maxlen`, the oldest entry drops out by itself.

A `deque` (pronounced "deck") is also the right choice for a queue:

```python
queue = deque(["job1", "job2"])
queue.append("job3")
print(queue.popleft())   # job1
```

Why not a list? With `list.pop(0)`, all the other elements have to move up by one place. With 100,000 elements, that's 100,000 steps. `popleft` always needs just one. In coding interviews, you need this for breadth-first search (BFS).

## A4. namedtuple and dataclass

```python
from collections import namedtuple

Hit = namedtuple("Hit", ["document", "score"])
hit = Hit("hr.pdf", 0.9)
print(hit.document, hit[1])     # hr.pdf 0.9
```

It's a tuple whose fields have names. You'll meet it in older code. For new code, a dataclass is usually better, because it has type hints and methods (Lesson 5).

## A5. itertools: tools for loops

```python
from itertools import batched, chain, combinations, groupby, islice, product

print(list(batched(["a", "b", "c", "d", "e"], 2)))    # [('a', 'b'), ('c', 'd'), ('e',)]
print(list(chain(["a"], ["b", "c"])))                 # ['a', 'b', 'c']
print(list(islice(range(1_000_000), 3)))              # [0, 1, 2]
print(list(product(["small", "large"], [0.0, 0.7])))
# [('small', 0.0), ('small', 0.7), ('large', 0.0), ('large', 0.7)]
print(list(combinations(["A", "B", "C"], 2)))         # [('A', 'B'), ('A', 'C'), ('B', 'C')]
```

What an AI Engineer uses them for:

| Tool | What it does | Use |
|---|---|---|
| `batched` | Groups of n (Python 3.12 and newer) | Send texts to an embedding API |
| `chain` | One after the other | Go through several files as if they were one |
| `islice` | Only the first n | Test a huge file with 100 lines |
| `product` | Every combination | Try all models with all temperatures |
| `combinations` | All pairs | Compare every model with every other one |
| `groupby` | Groups neighbours | See the trap below |

All of them deliver their elements one at a time, like a generator. So they work with data that wouldn't fit into memory.

**The trap with `groupby`:** it only groups elements that are **next to each other**. So you have to sort by the same key first:

```python
rows = [("hr", 1), ("it", 2), ("hr", 3)]
print([key for key, _ in groupby(rows, key=lambda r: r[0])])             # ['hr', 'it', 'hr']
print([key for key, _ in groupby(sorted(rows), key=lambda r: r[0])])     # ['hr', 'it']
```

In most cases, `defaultdict(list)` is simpler.

## A6. functools: tools for functions

`lru_cache` and `wraps` are in Lesson 6. Two more are worth knowing.

`partial` creates a new function in which some arguments are already filled in:

```python
from functools import partial, reduce

def ask(prompt, model, temperature):
    return f"{model}/{temperature}: {prompt}"

ask_strict = partial(ask, model="large", temperature=0.0)
print(ask_strict("What is RAG?"))     # large/0.0: What is RAG?
```

It's practical when a library expects a function with one argument, and yours has three.

`reduce` combines all elements step by step into one value:

```python
print(reduce(lambda a, b: a | b, [{"a": 1}, {"b": 2}, {"c": 3}]))    # {'a': 1, 'b': 2, 'c': 3}
```

For adding up, use `sum`. `reduce` quickly gets hard to read, so a normal loop is often the better choice.

---

# Part B: Regular expressions

## B1. What they're for

You want to find all the e-mail addresses in a text, so that you can remove them before the text goes to a model. With `"@" in text`, you only find out **that** there's one. You need a way to describe **what an address looks like**. A regular expression (**regex**) is such a pattern.

```python
import re

text = "Write to asha@example.com or to hr-team@example.org."
print(re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]*\w", text))
# ['asha@example.com', 'hr-team@example.org']
```

It looks like a cat walked over the keyboard. So let's build it up slowly. The `r` in front of the quotes is important: Python then leaves the backslashes alone (Lesson 1).

## B2. The building blocks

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

| Part of the pattern | Stands for | In `asha@example.com` |
|---|---|---|
| `[\w.+-]+` | The name | `asha` |
| `@` | The sign itself | `@` |
| `[\w-]+` | Name of the domain | `example` |
| `\.` | A real dot | `.` |
| `[\w.-]*\w` | The ending | `com` |

## B3. The functions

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

## B4. Groups: getting parts out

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

## B5. Greedy or not?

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

`(?:...)` is a group that isn't kept. Structured output is the better way to get JSON (Lesson 7), but you'll still see this pattern in many projects.

## B6. Removing personal data before the call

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

## B7. When not to use it

- For simple things: `text.startswith("Error")` is clearer and faster.
- For HTML and JSON: use a proper parser (`BeautifulSoup`, `json`).
- Careful with nested repetition such as `(a+)+$`. With certain texts, the search takes practically forever. If the text comes from a user, somebody can block your server with this. It's called **ReDoS**.

You can try out patterns on [regex101.com](https://regex101.com). Choose "Python" there, and don't paste any confidential data.

---

# Part C: Dates and times

## C1. The basic types

```python
from datetime import date, datetime, timedelta

day = date(2026, 12, 22)
moment = datetime(2026, 12, 22, 21, 30)
print(day.isoformat(), moment.isoformat())     # 2026-12-22 2026-12-22T21:30:00
print(day.strftime("%d %B %Y"))                # 22 December 2026
print(day + timedelta(days=30))                # 2027-01-21
print((date(2027, 1, 1) - day).days)           # 10
```

- `date` is a day, `datetime` is a day with a time.
- `timedelta` is a length of time. You can add it and subtract it, and that way you never have to think about how many days a month has.

From text to date and back:

```python
print(datetime.strptime("22/12/2026 21:30", "%d/%m/%Y %H:%M"))   # 2026-12-22 21:30:00
print(datetime.fromisoformat("2026-12-22T21:30:00+05:30"))       # 2026-12-22 21:30:00+05:30
```

`strptime` (p for "parse") reads a text, `strftime` (f for "format") writes one. For exchanging data between programs, always use the ISO format `2026-12-22`. It's unambiguous, and it sorts correctly even as text. `03/04/2026` means April in India and March in the USA.

## C2. Time zones: the source of many bugs

What time is "21:30"? It depends on where you are. A `datetime` without a time zone is called **naive**, one with a time zone is called **aware**.

```python
from datetime import timezone
from zoneinfo import ZoneInfo

utc = datetime(2026, 12, 22, 16, 0, tzinfo=timezone.utc)
india = utc.astimezone(ZoneInfo("Asia/Kolkata"))
print(india)               # 2026-12-22 21:30:00+05:30
print(utc == india)        # True      the same moment, shown differently
```

You can't compare or subtract the two kinds:

```python
try:
    datetime(2026, 12, 22) < utc
except TypeError as error:
    print(error)           # can't compare offset-naive and offset-aware datetimes
```

On Windows, `zoneinfo` needs the time zone data as an extra package: `pip install tzdata`.

**The rule that all professional teams follow:**

```mermaid
flowchart LR
    I["Input<br/>local time"] -->|"convert to UTC<br/>immediately"| S["Store and calculate<br/>always in UTC"]
    S -->|"convert only<br/>for display"| O["Output<br/>in the user's time zone"]
```

You get the current time with `datetime.now(timezone.utc)`. Don't use `datetime.utcnow()`. It returns a naive value, and Python has marked it as outdated.

**Real example:** a server in the cloud runs on UTC. A report "questions per day" groups by the date of the server. Everything that users in India ask between midnight and 5:30 in the morning ends up on the previous day. The numbers look almost right, and that's exactly why nobody notices.

## C3. Measuring how long something takes

```python
import time

start = time.perf_counter()
sum(range(100_000))
print(time.perf_counter() - start < 1)     # True
```

Use `perf_counter` and not `time.time()` for this. The normal clock can be corrected by the system in the middle of a measurement.

---

# Worked example: what do the logs say?

A model service writes one line per request. You want to know which model is slow and how many errors there are per day in India:

```python
import re
from collections import Counter, defaultdict
from datetime import datetime
from statistics import median
from zoneinfo import ZoneInfo

LOGS = """
2026-12-21T17:10:00+00:00 INFO model=small ms=420 user=asha@example.com
2026-12-21T19:05:00+00:00 ERROR model=large ms=9000 user=ravi@example.com
2026-12-21T19:20:00+00:00 INFO model=large ms=2100 user=asha@example.com
broken line
2026-12-22T03:00:00+00:00 INFO model=small ms=380 user=ravi@example.com
"""

LINE = re.compile(r"(?P<time>\S+) (?P<level>INFO|ERROR) model=(?P<model>\w+) ms=(?P<ms>\d+)")
INDIA = ZoneInfo("Asia/Kolkata")

times = defaultdict(list)
errors_per_day = Counter()
skipped = 0

for line in LOGS.strip().splitlines():
    match = LINE.match(line)
    if not match:
        skipped += 1
        continue
    times[match["model"]].append(int(match["ms"]))
    if match["level"] == "ERROR":
        day = datetime.fromisoformat(match["time"]).astimezone(INDIA).date()
        errors_per_day[day.isoformat()] += 1

for model, values in sorted(times.items()):
    print(f"{model:<6} {len(values)} requests, median {median(values):.0f} ms")
print("errors:", dict(errors_per_day))
print("skipped lines:", skipped)
```
```text
large  2 requests, median 5550 ms
small  2 requests, median 400 ms
errors: {'2026-12-22': 1}
skipped lines: 1
```

What to take from it:

- The error happened on 21 December in UTC but on 22 December in India.
- Lines that don't match are **counted** and not simply ignored. If 40 percent were skipped tomorrow, you'd want to know.
- The e-mail address of the user isn't read out at all. What you don't collect can't leak.

---

## Common beginner mistakes

- `groupby` without sorting first.
- Checking a key in a `defaultdict` with square brackets, and creating it by doing so.
- `list.pop(0)` in a long loop.
- Forgetting the `r` in front of a pattern.
- Using `.` when you mean a real dot.
- `.*` where `.*?` is needed.
- `match` instead of `fullmatch` when checking an input.
- Working with `datetime.now()` without a time zone on a server.
- Storing dates as `22/12/2026`.

---

## Interview questions with full answers

**Question 1: Which data structure do you use for the last n messages of a chat?**

**Answer:** `collections.deque(maxlen=n)`. When a new message comes in, the oldest drops out by itself. Adding and removing at both ends takes constant time.

**Follow-up:** Is the number of messages a good limit for a chatbot?

**Answer:** Only as a first version. The model has a limit on tokens, not on messages. It's better to remove the oldest messages until the tokens fit, and to always keep the system message.

---

**Question 2: What's the difference between a dict, a defaultdict and a Counter?**

**Answer:** With a dict, a missing key raises a `KeyError`. A `defaultdict` creates a default value and stores it. A `Counter` returns 0 for missing keys without storing them, and offers `most_common`.

**Follow-up:** How would you find the k most frequent words in a text?

**Answer:** `Counter(words).most_common(k)`. Counting is O(n). For a small k, `most_common` uses a heap internally, so it doesn't have to sort everything.

---

**Question 3: How do you deal with time zones in an application?**

**Answer:** Store and calculate everything in UTC with aware `datetime` objects, and convert to the user's time zone only for display. For reports per day, I decide explicitly in which time zone the day begins.

**Follow-up:** Why store the name of the zone and not only `+05:30`?

**Answer:** Many countries change their clocks in summer. The name `Europe/Berlin` contains these rules, a fixed offset doesn't. That's important for appointments in the future.

---

**Question 4: What's the difference between greedy and lazy in a regex?**

**Answer:** `.*` takes as many characters as possible, `.*?` as few as possible. When pulling out parts between two markers, you nearly always need the lazy version.

**Follow-up:** When would you not use a regex to extract JSON from the answer of a model?

**Answer:** Whenever the API supports structured output. A regex breaks as soon as the model changes its way of writing. And after extracting it, I'd check the result with Pydantic in any case.

---

## Exercises

Create `ex1.py` to `ex4.py` and `bonus.py` in this folder.

1. **`ex1.py`: word statistics.** From a longer text, print the 5 most frequent words, without the words in a small set of stop words. Then group all the words by their first letter with a `defaultdict`. *Hint: clean up punctuation first.*
2. **`ex2.py`: experiment plan.** Create all combinations of 2 models, 3 temperatures and 2 prompts with `product`. Split them into batches of 5 and print them numbered. *Hint: `batched` and `enumerate`.*
3. **`ex3.py`: redaction.** Extend `redact` with a rule for Indian PAN numbers (5 letters, 4 digits, 1 letter) and one for dates such as `22/12/2026`. Write at least 6 test cases, including 2 in which **nothing** must be replaced. *Hint: `\b`.*
4. **`ex4.py`: working hours.** Given a list of ISO times in UTC, count how many are within 9:00 and 18:00 in India, and how many are at a weekend there. *Hint: `astimezone`, `.hour`, `.weekday()`.*
5. **`bonus.py`: sliding window.** Write `RateLimiter(max_calls, seconds)` with a method `allow(now)`. It returns `True` if fewer than `max_calls` calls were allowed in the last `seconds`. Use a `deque` with the times. *Hint: remove old entries from the left first.*

---

## Quick self-check

1. What does `Counter("banana")["x"]` return?
2. Why is `deque.popleft()` better than `list.pop(0)`?
3. What does the pattern `\d{4}-\d{2}` match?
4. What does `re.search` return if it finds nothing?
5. In which time zone do you store times?
6. Which condition does `groupby` need?

<details>
<summary>Answers</summary>

1. `0`.
2. It takes the same time regardless of the length. With the list, all the elements have to move up.
3. Four digits, a hyphen, two digits, such as `2026-12`.
4. `None`. So check it before you use the match.
5. UTC, as an aware `datetime`.
6. The data has to be sorted by the same key.

</details>

**Previous:** [Lesson 9](../09_iterators_class_methods/notes.md) · **Next:** [Lesson 11: how Python works inside](../11_python_internals/notes.md)
