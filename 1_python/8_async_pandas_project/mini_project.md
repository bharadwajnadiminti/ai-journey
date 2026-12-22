# Mini project: an evaluation tool for AI models

This is the end of the Python part and the bonus exercise for this lesson. You'll build a tool that asks a model many questions at the same time, checks the answers and shows you where it's weak. Teams that run an AI product have a tool like this, and it's a good project to talk about in an interview.

**Time:** about two weekend sessions. Do it in the steps below, and only start the next step when the last one works.

## What it should do

```powershell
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

| File | What's in it | From lesson |
|---|---|---|
| `cases.jsonl` | At least 30 questions with `id`, `topic`, `question`, `expected`. Write them yourself | 4 |
| `schemas.py` | Pydantic models `Case` and `Result` | 7 |
| `models.py` | A base class `Model` with `async generate(prompt)`, and two fake models | 5, 8 |
| `scorers.py` | At least two scorers: `contains` and `exact`. Registered with a decorator | 6 |
| `runner.py` | Runs everything at the same time, with semaphore, timeout and retry | 8 |
| `report.py` | Turns the results into tables with Pandas | 8 |
| `evaluate.py` | Reads the command line and connects the parts | 3 |
| `test_*.py` | Tests with pytest, none of which needs the internet | 7 |

Create these files in a new folder `mini_project` next to this page.

## Step by step

**Step 1: the data.** Write `Case` and a function `load_cases(path)`. A broken line must be reported with its line number, and the rest should still be loaded. Test it with a file that has a broken line in the middle.

**Step 2: the fake models.** They're built so that you can predict their behaviour. For example, the small one knows fewer answers and is faster. Give both a fixed random seed, so that each run gives the same result.

**Step 3: the scorers.** A dictionary `SCORERS` and a decorator `@scorer` that adds functions to it, like the tool registry in Lesson 6. Test them well. A wrong scorer makes every result worthless.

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

- A cache on disk, so that a second run doesn't call the model again (Lesson 6, bonus).
- `--compare old.jsonl` shows which cases were right before and are wrong now. This is a **regression test** for prompts.
- A real model behind the same `Model` class. The rest of the code shouldn't have to change at all. If it does, look at Lesson 5 again.
