# 17: Mini project: an evaluation tool

**[Topic 5: Project and interviews](../README.md#topic-5-project-and-interviews)** · **Sub-topic 17 of 18** · [All topics](../README.md) · [Exercises for Topic 5](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [16: Pandas](../topic_04_performance_and_data/16_pandas.md) · **Next:** [18: Python interview preparation](18_interview_prep.md)

---

## Overview

You'll build a tool that asks a model many questions at the same time, checks the answers and shows you where it's weak. Teams that run an AI product have a tool like this, and it's a good project to talk about in an interview.

**Time:** about two weekend sessions. Do it in the steps below, and only start the next step when the last one works.

## What it should do

```shell
python evaluate.py cases.jsonl --models small large --at-once 5
```

```text
40 cases x 2 models = 80 calls in 3.1 seconds

model   cases  accuracy  errors  p50   p95   cost
large      40      0.95       1  1.21  1.95  0.84
small      40      0.78       2  0.40  0.71  0.09

Weakest: small / billing  0.50  (10 cases)

Failed cases saved to results/failures.jsonl
```

The numbers are only an example. Yours will look different.

## The files

| File | What's in it | From sub-topic |
|---|---|---|
| `cases.jsonl` | At least 30 questions with `id`, `topic`, `question`, `expected`. Write them yourself | 12 |
| `schemas.py` | Pydantic models `Case` and `Result` | 27 |
| `models.py` | A base class `Model` with `async generate(prompt)`, and two fake models | 15, 31 |
| `scorers.py` | At least two scorers: `contains` and `exact`. Registered with a decorator | 19 |
| `runner.py` | Runs everything at the same time, with semaphore, timeout and retry | 31 |
| `report.py` | Turns the results into tables with Pandas | 35 |
| `evaluate.py` | Reads the command line and connects the parts | 8 |
| `test_*.py` | Tests with pytest, none of which needs the internet | 26 |

Create these files in a new folder `mini_project` outside this repo, next to it. It's a project of its own, and you can put it on GitHub later.

```text
mini_project/
├── README.md
├── evaluate.py
├── schemas.py
├── models.py
├── scorers.py
├── runner.py
├── report.py
├── cases.jsonl
├── test_scorers.py
├── test_runner.py
└── results/          created by the program
```

## How the parts work together

```mermaid
flowchart LR
    C["cases.jsonl"] --> E["evaluate.py<br/>reads the command line"]
    E --> R["runner.py<br/>semaphore, timeout, retry"]
    M["models.py<br/>small and large"] --> R
    R --> S["scorers.py<br/>right or wrong?"]
    S --> T["list of Result"]
    T --> P["report.py<br/>tables with Pandas"]
    P --> O["failures.jsonl<br/>and the table"]
```

**How to read this diagram**

Follow a test question from the upper left to the lower right.

1. **`cases.jsonl`** contains the questions with the expected answers.
2. **`evaluate.py`** reads the command line, for example which model should be tested, and starts everything.
3. **`runner.py`** asks the models all the questions, several at once, with a timeout and with repetitions. The models themselves come from `models.py`.
4. **`scorers.py`** compares each answer with the expected one: right or wrong?
5. **A list of `Result` objects** holds all of it together: question, answer, right or wrong, duration.
6. **`report.py`** turns this into tables with Pandas and saves the wrong answers separately, so that you can read them.

Each file only knows its neighbours. The runner doesn't know what a table looks like, and the report doesn't know how a model is called. That's why you can write and test them one after the other.

## Step by step

**Step 1: the data.** Write `Case` and a function `load_cases(path)`. A broken line must be reported with its line number, and the rest should still be loaded. Test it with a file that has a broken line in the middle.

**Step 2: the fake models.** They're built so that you can predict their behaviour. For example, the small one knows fewer answers and is faster. Give both a fixed random seed, so that each run gives the same result.

**Step 3: the scorers.** A dictionary `SCORERS` and a decorator `@scorer` that adds functions to it, like the tool registry in [02: Decorators](../topic_01_advanced_python/02_decorators.md). Test them well. A wrong scorer makes every result worthless.

**Step 4: the runner, first for one case.** `run_case(...)` always returns a `Result`, even after an error. Then all of them with `gather` and a semaphore.

**Step 5: the report.** From a list of `Result` to a DataFrame, and from that to the two tables. Save the failures as JSONL, with question, expected answer and actual answer.

**Step 6: the command line.** `argparse` from the standard library is enough:

```python
import argparse

parser = argparse.ArgumentParser(description="Compare models on a set of questions")
parser.add_argument("cases")
parser.add_argument("--models", nargs="+", default=["small"])
parser.add_argument("--at-once", type=int, default=5)

args = parser.parse_args(["cases.jsonl", "--models", "small", "large"])   # a test without the terminal
print(args.cases, args.models, args.at_once)    # cases.jsonl ['small', 'large'] 5
```

In the real program, call `parse_args()` without a list. It then reads what you typed in the terminal. `--at-once` becomes `args.at_once`, with an underscore.

**Step 7: read the failures.** Look at `failures.jsonl` and sort the failures into groups: is the model wrong, is the scorer too strict, or is the expected answer bad? Write what you found in a `README.md` in the project folder. This step is what makes it an evaluation. Without it, it's only a number.

## You're done when

- [ ] the command from above works with your own 30 cases
- [ ] a broken line, a timeout and a failed call don't stop the run
- [ ] failed calls count as wrong and are shown separately
- [ ] it takes much less time with `--at-once 5` than with `--at-once 1`
- [ ] at least 10 tests pass
- [ ] no function is longer than about 25 lines, and all of them have type hints
- [ ] there's no `print` outside `evaluate.py`; everything else uses logging
- [ ] the README explains how to run it and what you learned from the failures

## If you want to go further

- A cache on disk, so that a second run doesn't call the model again ([02: Decorators](../topic_01_advanced_python/02_decorators.md) and [the bonus exercise of Topic 1](../topic_01_advanced_python/exercises/tasks.md)).
- `--compare old.jsonl` shows which cases were right before and are wrong now. This is a **regression test** for prompts.
- A real model behind the same `Model` class. The rest of the code shouldn't have to change at all. If it does, look at [Inheritance and composition](../../01_python_basics/topic_04_oop/15_inheritance_and_composition.md) again.

## How you'd talk about it in an interview

People will ask you about this project. These questions come up almost every time, and you should have an answer from your own experience:

**Question 1: Why did you build your own evaluation tool, although there are finished ones?**

**Answer:** To understand what they do. In a company, I'd first look at an existing tool. But the core is small: run cases, score them, compare, and look at the failures.

**Why it matters:** The question tests whether you can decide between building and buying.

**Real example:** With my own tool, I noticed that failed calls had been left out of the accuracy. Since then, I check this first with every finished tool.

**Follow-up:** What would you do differently today? **Answer:** Name something real from your project. "Nothing" isn't a good answer.

---

**Question 2: How do you know that your scorer is right?**

**Answer:** I took a sample of answers, judged them by hand, and compared this with the scorer. Every disagreement was either a bug in the scorer or an unclear expected answer.

**Why it matters:** A scorer that's too strict makes a good model look bad, and nobody notices, because only the number is looked at.

**Real example:** `exact` marked "24 days" as wrong because "24" was expected. For this kind of question, `contains` is the better choice.

**Follow-up:** And with free text answers? **Answer:** Then a second model can be the judge. It also has to be checked against judgements by people first.

## Resources

- [argparse](https://docs.python.org/3/library/argparse.html): reading the command line
- [JSON Lines](https://jsonlines.org/): the format of the cases and the failures
- [pytest: get started](https://docs.pytest.org/en/stable/getting-started.html): for the tests

---

**Practise:** [the exercises for Topic 5](exercises/tasks.md) cover all the sub-topics of Project and interviews.

**Previous:** [16: Pandas](../topic_04_performance_and_data/16_pandas.md) · **Next:** [18: Python interview preparation](18_interview_prep.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_05_python_project_and_interviews/17_mini_project.md)*
