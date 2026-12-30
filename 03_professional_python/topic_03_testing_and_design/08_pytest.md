# 8: Testing with pytest

**[Topic 3: Testing, validation and design](../README.md#topic-3-testing-validation-and-design)** · **Sub-topic 8 of 18** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [7: Dates and time zones](../topic_02_standard_library/07_dates_and_time_zones.md) · **Next:** [9: Pydantic](09_pydantic.md)

---

## Overview

A test is a small program that checks whether another one does what it should. pytest finds and runs these tests. With tests, you can change code without being afraid of breaking something unnoticed.

**After this sub-topic you can**

- write tests with `assert` and run them
- cover many cases with one test
- prepare data with fixtures
- test code that calls a model, without calling a model

**Why an AI Engineer needs it:** the answers of a model vary, but the code around it must be reliable: cutting texts, building prompts, reading answers, respecting limits. That's exactly what normal tests check. In interviews, "How do you test an LLM application?" is a standard question.

**Many fast tests at the bottom, few slow ones at the top, and an evaluation for the quality of the answers:**

```mermaid
flowchart BT
    U["<b>Many small tests</b><br/>with every change, in seconds:<br/>does each function work?"]
    I["<b>Fewer tests of several parts together</b><br/>with a fake model:<br/>do the parts fit together?"]
    E["<b>Evaluation</b><br/>with the real model, before a release:<br/>are the answers good?"]
    U --> I --> E
```

**How to read this diagram**

Read it from the bottom upwards. There are many tests at the bottom and few at the top.

1. **At the bottom, many small tests.** Each one checks a single function, such as cutting a text into passages. They take seconds, so you run them with every change.
2. **In the middle, fewer tests of several parts together.** They check whether search, prompt and answer fit together. The model is replaced by a fake one, so it's free and always gives the same answer.
3. **At the top, the evaluation.** Here the real model runs with real questions. It's about whether the answers are **good**. That costs money and time, so you do it before a release.

The three answer different questions. The small tests can all be green, and the answers can still be bad, because the prompt is bad. And the other way round, an evaluation doesn't tell you in which function a mistake is.

## 1. Why write tests?

You already test. You run your program, look at the output, and think: "Looks right." The problem is that you have to do this again after **every** change, for **everything** that could have been affected. Nobody does that.

An automatic test does it for you, in one second, as often as you like. The real benefit comes later. In three months, you'll want to change something in your own code and won't remember all the details. If the tests are green afterwards, you can be calm about it.

## 2. Your first test

Two files in the same folder. The code:

```python
# cleaner.py
def clean(text):
    return " ".join(text.split())

def chunk(text, size):
    if size <= 0:
        raise ValueError("size must be positive")
    words = text.split()
    return [" ".join(words[i:i + size]) for i in range(0, len(words), size)]
```

And the test:

```python
# test_cleaner.py
import pytest

from cleaner import chunk, clean

def test_clean_removes_extra_spaces():
    assert clean("  hello   world ") == "hello world"

def test_chunk_keeps_the_leftover():
    assert chunk("a b c d e", size=2) == ["a b", "c d", "e"]

def test_chunk_rejects_a_size_of_zero():
    with pytest.raises(ValueError, match="positive"):
        chunk("a b", size=0)
```

Run it:

```shell
uv run pytest -q
```
```text
...                                                                      [100%]
3 passed in 0.01s
```

pytest finds the tests by their names: files called `test_...py`, and in them, functions called `test_...`. There's nothing to register.

`pytest.raises` checks that an error **does** occur. The test fails if there's no error.

## 3. What it looks like when something breaks

Let's say somebody forgets the leftover in `chunk`:

```text
    def test_chunk_keeps_the_leftover():
>       assert chunk("a b c d e", size=2) == ["a b", "c d", "e"]
E       AssertionError: assert ['a b', 'c d'] == ['a b', 'c d', 'e']
E
E         Right contains one more item: 'e'
```

You see immediately what came out, what was expected, and what the difference is. That's why you give tests long, clear names. When `test_chunk_keeps_the_leftover` fails, you already know what's broken before you've read a single line.

## 4. A good test has three steps

```python
from cleaner import chunk

def test_chunks_have_the_right_size():
    text = "one two three four"                       # 1. prepare
    chunks = chunk(text, size=2)                      # 2. do it
    assert all(len(c.split()) <= 2 for c in chunks)   # 3. check
```

And think about **which** cases you test. The normal case is the least interesting. Mistakes hide at the edges: an empty text, exactly one element, a size that doesn't divide evenly, a value of 0, strange characters.

```mermaid
flowchart LR
    A["Arrange<br/>prepare the input"] --> B["Act<br/>call the one function"] --> C["Assert<br/>compare with what's expected"]
```

**How to read this diagram**

Every good test consists of three steps, from left to right. Take a function that cuts a text into passages.

1. **Arrange:** you prepare the input, for example the text `"a b c d e"` and the size 2.
2. **Act:** you call the function **once**. Only this one call is being tested.
3. **Assert:** you compare the result with what you expect, so `["a b", "c d", "e"]`.

If you put an empty line between the three parts, every reader sees at once what's being tested.

**Two signs of a bad test:** the first part is 30 lines long, which means that the function needs too much. Or there are several calls and several asserts, one after the other. If it fails, you first have to find out which of them it was. Better make several tests out of it.

## 5. Many cases in one test

```python
import pytest

from cleaner import clean

@pytest.mark.parametrize("raw, expected", [
    ("hello", "hello"),
    ("  hello  ", "hello"),
    ("a\n\nb", "a b"),
    ("", ""),
])
def test_clean(raw, expected):
    assert clean(raw) == expected
```

This is **one** function but four tests. If the third fails, you're told exactly that, and the others still run. The `@pytest.mark.parametrize` is a decorator with settings, as in [02: Decorators](../topic_01_advanced_python/02_decorators.md).

## 6. Fixtures: preparing things for tests

If several tests need the same preparation, write it once as a **fixture**:

```python
import json
import pytest

@pytest.fixture
def eval_file(tmp_path):
    path = tmp_path / "cases.json"
    path.write_text(json.dumps([{"question": "2+2?", "expected": "4"}]), encoding="utf-8")
    return path

def test_loads_the_cases(eval_file):
    cases = json.loads(eval_file.read_text(encoding="utf-8"))
    assert cases[0]["expected"] == "4"
```

A test asks for a fixture by using its name as a parameter. pytest sees `eval_file`, runs the fixture, and passes in the result.

`tmp_path` is a finished fixture from pytest: a fresh, empty folder for each test. So your tests never leave files lying around.

If something has to be tidied up afterwards, use `yield` instead of `return`. Everything after `yield` runs at the end. You know the principle from the context managers.

```mermaid
sequenceDiagram
    participant P as pytest
    participant F as fixture eval_file
    participant T as your test
    P->>P: sees the parameter eval_file
    P->>F: run up to yield or return
    F-->>T: hands over the prepared file
    T->>T: runs and checks
    P->>F: the part after yield tidies up
```

**How to read this diagram**

Time runs from top to bottom. On the left is pytest, in the middle your fixture and on the right your test.

1. **pytest sees that your test has a parameter called `eval_file`.** It looks for a fixture with exactly this name.
2. **It runs the fixture up to `yield`** (or `return`). A small file with test questions is created there.
3. **The fixture hands over the file** to your test.
4. **Your test runs** and checks something.
5. **pytest continues the fixture after `yield`,** and it tidies up. This also happens if the test has failed.

So you never call the fixture yourself. The name of the parameter is enough. Beginners often look for the place where it's called and don't find one.

Every test gets a fresh file. That's why one test can't disturb another.

## 7. Testing code that calls a model

This is the most important section for AI work. A real model call in a test is **slow**, costs **money**, needs a **key** and gives a **different answer** every time. So in tests, you replace the model with a fake one.

This only works if the function receives the model from outside:

```python
# answering.py
def answer(question, search, model):
    passages = search(question)
    if not passages:
        return "I don't know."
    return model(f"Answer from these passages: {passages}\n\n{question}")
```

```python
from answering import answer

def test_no_model_call_without_passages():
    calls = []

    def fake_model(prompt):
        calls.append(prompt)
        return "invented answer"

    result = answer("What is X?", search=lambda q: [], model=fake_model)

    assert result == "I don't know."
    assert calls == []                      # the model was never asked!

def test_the_passages_are_in_the_prompt():
    prompts = []
    answer("How many days?", search=lambda q: ["24 days of leave"], model=lambda p: prompts.append(p))
    assert "24 days of leave" in prompts[0]
```

Look at what's being tested here. It isn't "is the model clever?". It's **your** code: does it ask the model at the right time, with the right content? The quality of the answers is measured separately, with an evaluation.

Passing things in from outside is called **dependency injection**. The name sounds complicated, but it's only that: a parameter.

If you can't pass it in, `monkeypatch` helps. It replaces something for the duration of one test and puts it back afterwards:

```python
import os

def test_reads_the_model_from_the_environment(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "large")
    assert os.environ["LLM_MODEL"] == "large"
```

```mermaid
flowchart LR
    C["your function"] --> Q{"which client<br/>was passed in?"}
    Q -->|"in production"| R["real model<br/>slow, costs money,<br/>varies"]
    Q -->|"in the test"| F["fake client<br/>fast, free,<br/>always the same"]
```

**How to read this diagram**

On the left is your function, for example `answer(question, client)`. The model client is passed in from outside, and that's what makes this possible.

1. **In production,** you pass in the real client. It's slow, it costs money, and the answer is slightly different each time.
2. **In the test,** you pass in a fake client. It has the same method, but it returns a fixed text immediately.

Your function doesn't notice the difference.

What do you test with this? Not whether the model is clever. You test **your** code: is the document in the prompt? Is an empty answer handled? Does it try again if the first call fails? For the last one, you build a fake that raises an error the first time and answers the second time. With a real model, you couldn't trigger this on purpose.

## 8. Commands you need

| Command | What it does |
|---|---|
| `uv run pytest -q` | Runs everything, short output |
| `uv run pytest test_cleaner.py` | Only this file |
| `uv run pytest -k leftover` | Only tests with "leftover" in the name |
| `uv run pytest -x` | Stops at the first failure |
| `uv run pytest --lf` | Only the ones that failed last time |
| `uv run pytest -s` | Also shows your `print` output |

## 9. What's worth testing?

You can't test everything. These cases find the most mistakes:

| Case | Example for a function that cuts texts |
|---|---|
| Normal | A text that gives three pieces |
| Empty | `""` |
| Exactly at the limit | A text with exactly the length of one piece |
| One more than the limit | One word more |
| Invalid | Size 0, or an overlap that's larger than the size |
| Strange characters | Hindi, emojis, line breaks |

And one rule that pays off more than all the others: **for each bug that you repair, first write a test that shows it.** The test fails, you repair the code, and the test passes. This bug never comes back unnoticed.

```python
def split_sources(answer: str) -> list[str]:
    """Return the file names after 'Sources:'."""
    _, marker, sources = answer.partition("Sources:")
    return [s.strip() for s in sources.split(",") if s.strip()]

def test_answer_without_sources():          # a user reported a crash here
    assert split_sources("I don't know.") == []

def test_spaces_and_empty_entries():
    assert split_sources("24 days. Sources: hr.pdf, , faq.pdf ") == ["hr.pdf", "faq.pdf"]

test_answer_without_sources()
test_spaces_and_empty_entries()
print("both passed")          # both passed
```

(Normally, pytest calls the functions. The three lines at the end are only there so that you can try out the example directly.)

## How an AI Engineer uses this

In an AI project, there are two kinds of checks, and they answer different questions:

| | Tests with pytest | Evaluation |
|---|---|---|
| Question | Does my code work? | Are the answers good? |
| Model | A fake one | The real one |
| Result | Passed or failed | A percentage, such as 87 percent right |
| Duration | Seconds | Minutes, and it costs money |
| When | With every change | Before a release, or after a change to the prompt |

Both can be connected. A test may compare the result of the evaluation with a limit, so that a worse version doesn't reach the users:

```python
def accuracy(results: list[bool]) -> float:
    return sum(results) / len(results) if results else 0.0

def test_quality_has_not_dropped():
    results = [True] * 87 + [False] * 13        # in reality: read from the last evaluation
    assert accuracy(results) >= 0.85, "accuracy is below the agreed 85 percent"

test_quality_has_not_dropped()
print(accuracy([True, True, False]) > 0.6)      # True
```

Don't demand exactly 87 percent here. The answers of a model vary slightly, and a test that fails at random is soon ignored by everybody.

## Common mistakes

- Tests that depend on each other or on the order.
- Real model calls in normal tests.
- Testing only the normal case.
- Testing how something is done instead of what comes out. Then every improvement breaks the tests, although nothing is wrong.
- Comparing floats with `==`. Use `pytest.approx`.
- Writing a test that can't fail. Break the code on purpose once, and see whether the test notices.

## Interview questions with answers

**Question 1: How do you test code that calls an LLM?**

**Answer:** I separate two things. My own logic, such as building prompts, reading answers and handling errors, is tested with pytest and a fake model that gives fixed answers. The quality of the real answers is measured separately, with a set of test questions and a score.

**Why it matters:** Tests with a real model are slow, cost money and give a different result each time. After a while, nobody trusts them any more, and nobody runs them.

**Follow-up:** What do you test with the fake model in particular?

**Answer:** The unpleasant cases: broken JSON, an empty answer, a timeout, a 429 that works the second time. With a real model, I could hardly produce these on purpose.

---

**Question 2: What makes a good test?**

**Answer:** It checks one thing, it's fast, it doesn't depend on other tests, and when it fails, its name already says what's wrong.

**Why it matters:** Nobody runs slow or unreliable tests. Then they're worthless.

**Real example:** `test_empty_question_is_refused` says everything. `test_answer_2` tells you nothing when it fails on the server at night.

**Follow-up:** What's arrange, act, assert? **Answer:** The three steps of a test: prepare the data, call the function, check the result.

---

**Question 3: What's a fixture?**

**Answer:** A function that prepares something for tests, such as a temporary folder, a client or example data. A test asks for it by using its name as an argument.

**Why it matters:** The preparation is written only once, and with `yield`, a fixture also tidies up after the test.

**Real example:** `tmp_path` is a ready-made fixture. Every test gets its own empty folder, so tests can write files without getting in each other's way.

**Follow-up:** What does `scope="session"` mean? **Answer:** The fixture is created only once for the whole test run. That's useful for expensive things, such as a database.

---

**Question 4: Your function calls the model directly. How do you make it testable?**

**Answer:** I pass the model in as an argument. In the application, that's the real client, and in the test a small class with prepared answers.

**Why it matters:** This separates your logic from the network. The test is fast, free and always gives the same result.

**Real example:** `answer(question, search, model)` is tested with a search that finds nothing. The test shows that the model isn't even asked and the user gets "I don't know."

**Follow-up:** What if you can't change the function? **Answer:** `monkeypatch` replaces the function during the test. That's the second-best solution, because the test then depends on where the function is imported.

### More questions, short answers

1. **What's a fixture in pytest?** Reusable preparation for tests. A test asks for it by using its name as a parameter. With `yield`, it can also tidy up.
2. **How do you test code that calls an LLM?** I pass the model in from outside and use a fake in the tests. I test my own logic with it. I measure the quality of the answers separately with an evaluation.
3. **What's dependency injection?** A function or class receives what it needs from outside, instead of creating it itself. This makes it replaceable and testable.

## Quick revision

```python
import pytest

@pytest.mark.parametrize("text, expected", [("", 0), ("a b", 2)])
def test_word_count(text, expected):
    assert len(text.split()) == expected

def test_invalid_size():
    with pytest.raises(ValueError, match="size"):
        raise ValueError("size must be positive")
```

| Command | What it does |
|---|---|
| `pytest -q` | Run everything |
| `pytest -k name` | Only tests with this word in the name |
| `pytest -x` | Stop at the first failure |
| `pytest --lf` | Only what failed last time |

## Quick self-check

1. How does pytest recognise a test?
2. Why does the test with the fake model check `calls == []`?
3. What do you do first when a user reports a bug?
4. Why isn't `assert accuracy == 0.87` a good test for a model?

<details>
<summary>Answers</summary>

1. By the name: a file `test_...py` and a function `test_...`.
2. It proves that no expensive model call happens when nothing was found.
3. Write a test that shows it. Then repair the code.
4. The answers vary. Check a minimum with a bit of room.

</details>

## Resources

- [pytest: get started](https://docs.pytest.org/en/stable/getting-started.html): the first test in five minutes
- [pytest: fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html): everything about preparing and tidying up
- [pytest: parametrize](https://docs.pytest.org/en/stable/how-to/parametrize.html): many cases with one test
- [unittest.mock](https://docs.python.org/3/library/unittest.mock.html): finished fake objects from the standard library

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Testing, validation and design.

**Previous:** [7: Dates and time zones](../topic_02_standard_library/07_dates_and_time_zones.md) · **Next:** [9: Pydantic](09_pydantic.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_03_testing_and_design/08_pytest.md)*
