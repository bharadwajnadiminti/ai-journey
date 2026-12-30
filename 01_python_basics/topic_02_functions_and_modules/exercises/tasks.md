# Exercises for Topic 2: Functions and modules

[All topics](../../README.md)

**Sub-topics:** [6: Functions and arguments](../06_functions_and_arguments.md) · [7: Scope, lambda and functions as values](../07_scope_and_lambda.md) · [8: Modules and packages](../08_modules_and_packages.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | Token helpers | [6](../06_functions_and_arguments.md) | [`ex1.py`](ex1.py) |
| Exercise 2 | Model router as a function | [6](../06_functions_and_arguments.md) | [`ex2.py`](ex2.py) |
| Exercise 3 | Prompt builder function | [6](../06_functions_and_arguments.md) | [`ex3.py`](ex3.py) |
| Exercise 4 | Your own module | [8](../08_modules_and_packages.md) | [`llm_utils.py`](llm_utils.py), [`ex4_main.py`](ex4_main.py) |
| Bonus | Eval harness as functions | [6](../06_functions_and_arguments.md), [7](../07_scope_and_lambda.md) | [`bonus.py`](bonus.py) |

---

## Exercise 1: Token helpers

**File:** [`ex1.py`](ex1.py) · **Sub-topics:** [6](../06_functions_and_arguments.md)

Write two small functions that estimate tokens and calculate costs, with docstrings.

**The full task**

```text
Write two functions:

  estimate_tokens(text, chars_per_token=4)
      Returns the estimated token count as an int, rounded UP.

  fits_in_context(text, context_limit)
      Returns True if the estimated tokens are <= context_limit, else False.
      It must CALL estimate_tokens, not repeat its maths.

Then test them:
  - estimate_tokens("Hello")                       -> should be 2
  - estimate_tokens("Hello", chars_per_token=2)    -> should be 3
  - estimate_tokens("")                            -> what should this be?
  - fits_in_context("a" * 200, 50)                 -> True or False?
  - fits_in_context("a" * 201, 50)                 -> True or False?
Print each result with a label.

Hints:
  - import math at the top; math.ceil() rounds up.
  - Functions should RETURN values. Do the printing outside them.
  - Add a one-line docstring under each def.
```

**Expected result**

```text
estimate_tokens('Hello')                    -> 2
estimate_tokens('Hello', chars_per_token=2) -> 3
estimate_tokens('')                         -> 0
fits_in_context('a' * 200, 50)              -> True
fits_in_context('a' * 201, 50)              -> False
```

**Solution:** [`ex1.py`](../solutions/ex1.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Exercise 2: Model router as a function

**File:** [`ex2.py`](ex2.py) · **Sub-topics:** [6](../06_functions_and_arguments.md)

Turn the model router from sub-topic [04: Conditions and loops](../../topic_01_fundamentals/04_conditions_and_loops.md) into a function that returns the model name.

**The full task**

```text
Write  route_model(estimated_tokens, is_urgent, user_tier="free")
that RETURNS the model name, using the same rules as exercise 5 of Topic 1:
  1. estimated_tokens > 8000   -> "large-context-model"
  2. is_urgent is True         -> "fast-model"
  3. user_tier == "premium"    -> "best-model"
  4. anything else             -> "cheap-model"

Then run it on all these cases with ONE for loop (no copy-pasting!):
```

**Read more:** [Exercise 5 of Topic 1](../../topic_01_fundamentals/exercises/tasks.md)

**Expected result**

```text
9500 tokens | urgent=False | tier=free -> large-context-model
1200 tokens | urgent=True | tier=premium -> fast-model
300 tokens | urgent=False | tier=premium -> best-model
300 tokens | urgent=False | tier=free -> cheap-model
Keyword call -> best-model
```

**Solution:** [`ex2.py`](../solutions/ex2.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Exercise 3: Prompt builder function

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [6](../06_functions_and_arguments.md)

Write a function that builds a prompt from its parts, with defaults, and refuses bad input.

**The full task**

```text
Write  build_prompt(role, question, rules=None)  that returns a prompt string:

  You are a <role>.
  Rules:
  - <rule 1>
  - <rule 2>

  Question: <question>

Requirements:
  - Strip spaces from role and question; make sure the question ends with "?".
  - If rules is None or an empty list, leave out the whole "Rules:" section.
  - Raise a ValueError if the question is empty after stripping.

Test with:
  build_prompt("SQL expert", "what is a CTE", ["Answer in 3 bullets", "Use simple words"])
  build_prompt("  data analyst ", "How do joins work?")
  build_prompt("tutor", "   ")      # should raise ValueError

Hints:
  - Why rules=None and NOT rules=[] as the default? (Read the part in the notes on
    mutable defaults, then answer in a comment.)
  - Build the rules part with a for loop, adding one line at a time.
  - raise ValueError("question must not be empty")
```

**Expected result**

```text
You are a SQL expert.
Rules:
- Answer in 3 bullets
- Use simple words

Question: what is a CTE?

You are a data analyst.

Question: How do joins work?

Error: question must not be empty
```

**Solution:** [`ex3.py`](../solutions/ex3.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Exercise 4: Your own module

**File:** [`llm_utils.py`](llm_utils.py), [`ex4_main.py`](ex4_main.py) · **Sub-topics:** [8](../08_modules_and_packages.md)

Put two functions into their own module and use them from a second file. Look at when the self-test at the bottom of the module runs.

**The full task**

**`llm_utils.py`**

```text
Put these two functions in THIS file:

  estimate_tokens(text, chars_per_token=4) -> int
      (copy your version from ex1.py)

  calculate_cost(input_tokens, output_tokens,
                 input_price_per_million, output_price_per_million) -> float
      Returns the cost of one request in USD.

At the bottom, add an  if __name__ == "__main__":  block that runs a quick
self-test (for example, check calculate_cost(3_500, 800, 0.15, 0.60) is about
0.001005, the answer from exercise 2 of Topic 1).

Then do part 2 in ex4_main.py.
```

**Read more:** [Exercise 2 of Topic 1](../../topic_01_fundamentals/exercises/tasks.md)

**`ex4_main.py`**

```text
  1. Import estimate_tokens and calculate_cost from llm_utils.
  2. For the prompt below, estimate input tokens, assume output_tokens = 300,
     and print the cost of one request and of 10,000 requests
     (prices: $0.15 input, $0.60 output, per million tokens).
  3. Run llm_utils.py directly, then run ex4_main.py.
     In a comment, explain why the self-test only printed in ONE of the two runs.

Hints:
  - from llm_utils import estimate_tokens, calculate_cost
  - Run both files from inside this folder so Python finds llm_utils.
```

**Expected result**

```text
Input tokens             : 44
Output tokens            : 300
Cost per request         : $0.000187
Cost for 10,000 requests : $1.87
```

**Solution:** [`llm_utils.py`](../solutions/llm_utils.py), [`ex4_main.py`](../solutions/ex4_main.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Bonus: Eval harness as functions

**File:** [`bonus.py`](bonus.py) · **Sub-topics:** [6](../06_functions_and_arguments.md), [7](../07_scope_and_lambda.md)

Turn the eval harness from sub-topic [05: Dicts, tuples and sets](../../topic_01_fundamentals/05_dicts_tuples_sets.md) into two functions that can be used for any dataset.

**The full task**

```text
Write two functions:

  normalize(text) -> str
      lower-case and strip the text.

  score_predictions(results) -> dict
      Returns a dict like:
      {"correct": 3, "total": 5, "accuracy": 0.6, "failures": [<failed items>]}
      Use normalize() for the comparison.

Then print a short report from the returned dict (accuracy as a %, and
each failure on its own line).

Edge case: what should score_predictions([]) return? Make sure it doesn't
crash with ZeroDivisionError.
```

**Expected result**

```text
===== Evaluation report =====
Accuracy: 60.00% (3/5)

Failures:
- What is 2 + 2? | expected: 4 | got: five
- Opposite of hot? | expected: cold | got: warm

Empty input: {'correct': 0, 'total': 0, 'accuracy': 0.0, 'failures': []}
```

**Solution:** [`bonus.py`](../solutions/bonus.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.
