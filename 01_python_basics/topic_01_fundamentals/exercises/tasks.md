# Exercises for Topic 1: Fundamentals

[All topics](../../README.md)

**Sub-topics:** [1: Setup and variables](../01_setup_and_variables.md) · [2: Numbers and strings](../02_numbers_and_strings.md) · [3: Lists and copies](../03_lists_and_copies.md) · [4: Conditions and loops](../04_conditions_and_loops.md) · [5: Dicts, tuples and sets](../05_dicts_tuples_sets.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | Model config card | [1](../01_setup_and_variables.md) | [`ex1.py`](ex1.py) |
| Exercise 2 | Token cost calculator | [2](../02_numbers_and_strings.md) | [`ex2.py`](ex2.py) |
| Exercise 3 | Prompt builder | [2](../02_numbers_and_strings.md) | [`ex3.py`](ex3.py) |
| Exercise 4 | Eval scores | [3](../03_lists_and_copies.md) | [`ex4.py`](ex4.py) |
| Exercise 5 | Model router | [4](../04_conditions_and_loops.md) | [`ex5.py`](ex5.py) |
| Exercise 6 | Batch token report | [4](../04_conditions_and_loops.md) | [`ex6.py`](ex6.py) |
| Exercise 7 | Word counter | [5](../05_dicts_tuples_sets.md) | [`ex7.py`](ex7.py) |
| Exercise 8 | Mini eval harness | [5](../05_dicts_tuples_sets.md) | [`ex8.py`](ex8.py) |
| Bonus 1 | Rough token estimator | [2](../02_numbers_and_strings.md) | [`bonus1.py`](bonus1.py) |
| Bonus 2 | Chat history loop | [4](../04_conditions_and_loops.md) | [`bonus2.py`](bonus2.py) |

---

## Exercise 1: Model config card

**File:** [`ex1.py`](ex1.py) · **Sub-topics:** [1](../01_setup_and_variables.md)

Store the settings of a model call in variables of the right type and print them as a tidy card.

**The full task**

```text
Create variables for a model name, max tokens, temperature and a streaming flag.
Print each with its type(), then print a one-line summary with an f-string, like:
  Model gpt-4o-mini | 500 tokens | temp 0.70 | streaming: True
(temperature always 2 decimals)
```

**Hints**

- Text, float, int and bool: decide for each setting which one it is.

**Expected result**

```text
gpt-4o-mini <class 'str'>
500 <class 'int'>
0.70 <class 'float'>
True <class 'bool'>
Model gpt-4o-mini | 500 tokens | temp 0.70 | streaming: True
```

**Solution:** [`ex1.py`](../solutions/ex1.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Exercise 2: Token cost calculator

**File:** [`ex2.py`](ex2.py) · **Sub-topics:** [2](../02_numbers_and_strings.md)

Calculate what one request, one day and one month cost, with separate prices for input and output.

**The full task**

```text
Given:
  input_tokens  = 3_500
  output_tokens = 800
  input price   = $0.15 per 1 million tokens
  output price  = $0.60 per 1 million tokens

Compute and print, nicely formatted:
  1. Cost of ONE request in USD
  2. Cost of 20,000 requests per day in USD
  3. Monthly cost in rupees (1 USD = Rs 85, 30 days)

Hints:
  - Do all the dollar maths first, convert to rupees last.
  - Put fixed numbers (prices, rate, days) in clearly named variables,
    never type 85 or 30 directly inside a formula.
  - Try the ":," and ":.2f" format specs, for example f"{x:,.2f}".
```

**Expected result**

```text
Cost per request : $0.001005
Daily cost       : $20.10
Monthly cost     : Rs 51,255.00
```

**Solution:** [`ex2.py`](../solutions/ex2.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Exercise 3: Prompt builder

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [2](../02_numbers_and_strings.md)

Clean a role and a question, and put them together into one prompt with clear sections.

**The full task**

```text
1. Using input(), ask the user for their role (for example "SQL expert")
   and a question.
2. Clean the question: strip extra spaces, and make sure it ends with "?".
3. Build a multi-line f-string prompt with:
     - a role line   (You are a ...)
     - one rule      (for example answer in 3 bullet points)
     - the question
4. Print the prompt and its character count.

Hints:
  - input() always returns a str.
  - Look at the .endswith() string method.
  - Triple quotes (f"""...""") let a string span several lines.
```

**Expected result**

With the inputs `SQL expert`, `What is a window function?`:

```text
Enter your role (for example SQL expert): Enter your question:
Generated prompt:
You are a SQL expert.
Answer in exactly 3 bullet points.

Question: What is a window function?
Character count: 94
```

**Solution:** [`ex3.py`](../solutions/ex3.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Exercise 4: Eval scores

**File:** [`ex4.py`](ex4.py) · **Sub-topics:** [3](../03_lists_and_copies.md)

Work out the average, the best and the worst score of a list, and count how many are above a limit.

**The full task**

```text
scores = [0.72, 0.88, 0.65, 0.91, 0.79]

Print:
  1. The average score (2 decimals)
  2. The highest and the lowest score
  3. The top 3 scores in descending order
  4. How many scores are above 0.75
Do NOT modify the original list.

Hints:
  - max(), min(), sum(), len()
  - sorted(..., reverse=True) returns a NEW list; .sort() changes the original.
  - Slicing: my_list[:3]
  - For the count: no loops yet. Sort the scores and find where they cross 0.75,
    or leave this part and come back after sub-topic 04.
```

**Read more:** [04: Conditions and loops](../04_conditions_and_loops.md)

**Expected result**

```text
Average  : 0.79
Highest  : 0.91
Lowest   : 0.65
Top 3    : [0.91, 0.88, 0.79]
Above 0.75: 3
Original : [0.72, 0.88, 0.65, 0.91, 0.79]
```

**Solution:** [`ex4.py`](../solutions/ex4.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Exercise 5: Model router

**File:** [`ex5.py`](ex5.py) · **Sub-topics:** [4](../04_conditions_and_loops.md)

Choose a model for a request, depending on its length and on whether it's urgent.

**The full task**

```text
Real AI apps send each request to a different model to save money.
Write the routing rules below and test them on the 3 cases given.

Rules, checked in THIS order:
  1. estimated_tokens > 8000           -> "large-context-model"
  2. is_urgent is True                 -> "fast-model"
  3. user_tier == "premium"            -> "best-model"
  4. anything else                     -> "cheap-model"

Print one line per case, like:
  Case 1: 9500 tokens, urgent=False, tier=free -> large-context-model

Test cases (run your rules on each one):
  Case 1: estimated_tokens = 9500, is_urgent = False, user_tier = "free"
  Case 2: estimated_tokens = 1200, is_urgent = True,  user_tier = "premium"
  Case 3: estimated_tokens = 300,  is_urgent = False, user_tier = "premium"

Question to answer in a comment: in Case 2 two rules match. Which one wins, and why?

Hints:
  - Only the FIRST true branch of an if/elif chain runs.
  - For now it's fine to copy the if-block 3 times. In sub-topic 06 (functions)
    you'll learn how to write it once.
```

**Read more:** [06: Functions and arguments](../../topic_02_functions_and_modules/06_functions_and_arguments.md)

**Expected result**

```text
Case 1: 9500 tokens, urgent=False, tier=free -> large-context-model
Case 2: 1200 tokens, urgent=True, tier=premium -> fast-model
Case 3: 300 tokens, urgent=False, tier=premium -> best-model
```

**Solution:** [`ex5.py`](../solutions/ex5.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Exercise 6: Batch token report

**File:** [`ex6.py`](ex6.py) · **Sub-topics:** [4](../04_conditions_and_loops.md)

Go through the token counts of a batch with a loop. Report the heavy requests, the total and the average.

**The full task**

```text
token_counts holds the tokens used by each request in a batch job.

Using a for loop (no sum() or max() allowed for this one!):
  1. Compute the total tokens.
  2. Print every request that used MORE than 3000 tokens, with its position,
     like:  Request #3 is heavy: 4000 tokens   (number requests from 1, not 0)
  3. Count how many heavy requests there were.
  4. Print the average tokens per request (1 decimal).

Hints:
  - Start with total = 0 before the loop and add inside it.
  - enumerate(token_counts, start=1) gives you (position, value) pairs.
```

**Expected result**

```text
Request #3 is heavy: 4000 tokens
Request #6 is heavy: 6100 tokens
Total tokens               : 17950
Heavy requests             : 2
Average tokens per request : 2564.3
```

**Solution:** [`ex6.py`](../solutions/ex6.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Exercise 7: Word counter

**File:** [`ex7.py`](ex7.py) · **Sub-topics:** [5](../05_dicts_tuples_sets.md)

Count how often each word appears in a text, and print the most frequent ones.

**The full task**

```text
Counting words is the idea behind bag-of-words and keyword search,
which hybrid search in RAG still uses today.

  1. Lower-case the text and split it into words.
  2. Remove the punctuation . , ? from each word.
  3. Build a dict  {word: count}.
  4. Print each word and its count.
  5. Print the most frequent word and how many times it appears.

Hints:
  - word.strip(".,?") removes those characters from both ends.
  - counts.get(word, 0) returns 0 when the word isn't in the dict yet.
  - For step 5, keep track of best_word and best_count while you loop
    over counts.items().
```

**Expected result**

```text
rag: 2
retrieves: 1
documents: 2
the: 3
model: 2
reads: 1
then: 1
answers: 1
is: 1
better: 1
than: 1
fine-tuning: 1
Most frequent word: 'the' (3 times)
```

**Solution:** [`ex7.py`](../solutions/ex7.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Exercise 8: Mini eval harness

**File:** [`ex8.py`](ex8.py) · **Sub-topics:** [5](../05_dicts_tuples_sets.md)

Compare predicted answers with expected ones and report the accuracy and the failures.

**The full task**

```text
This is the shape of a real LLM eval: each item has a question,
the expected answer, and what the model predicted.

  1. Loop over the results.
  2. A prediction is correct if it matches the expected answer
     ignoring case and extra spaces ("  Paris " == "paris").
  3. Print every FAILED item, like:
       FAIL: What is 2 + 2? | expected: 4 | got: five
  4. Print the accuracy as a percentage, like:  Accuracy: 60.00% (3/5)

Hints:
  - item["predicted"] reads a value from a dict.
  - Clean both sides the same way before comparing.
  - The ":.2%" format spec turns 0.6 into 60.00%.
```

**Expected result**

```text
FAIL: What is 2 + 2? | expected: 4 | got: five
FAIL: Opposite of hot? | expected: cold | got: warm
Accuracy: 60.00% (3/5)
```

**Solution:** [`ex8.py`](../solutions/ex8.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Bonus 1: Rough token estimator

**File:** [`bonus1.py`](bonus1.py) · **Sub-topics:** [2](../02_numbers_and_strings.md)

Estimate the tokens of a prompt from its number of characters, and check whether it fits into a limit.

**The full task**

```text
Rule of thumb: 1 token is about 4 characters of English text.

1. Take a prompt string and estimate its token count.
2. Print whether it fits within context_limit = 50 tokens.
3. Test it on the prompt you built in ex3.py.

Think about it: what should happen when the estimate is a decimal like 12.25?

Hints:
  - Compare round(), // and math.ceil(). Which one is the SAFE choice
    when you must never go over a limit?
  - math.ceil needs "import math" at the top of the file.
```

**Expected result**

```text
Characters       : 97
Estimated tokens : 25
Context limit    : 50
Fits in limit?   : True
```

**Solution:** [`bonus1.py`](../solutions/bonus1.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.

---

## Bonus 2: Chat history loop

**File:** [`bonus2.py`](bonus2.py) · **Sub-topics:** [4](../04_conditions_and_loops.md)

Write a chat in the terminal that remembers its messages and ends when the person types exit.

**The full task**

```text
Chat APIs (OpenAI, Anthropic, Gemini) take the conversation as a list
of dicts like {"role": "user", "content": "..."}. Build that list.

  1. Keep asking the user for a message with input(), in a while loop.
  2. If they type "exit" (any case, for example "EXIT"), stop the loop.
  3. If the message is empty or only spaces, print a warning and ask again
     without saving it.
  4. Otherwise, append {"role": "user", "content": <cleaned message>}
     to a list called messages.
  5. After the loop, print every message with its number, and the total
     number of characters across all messages.

Hints:
  - while True: ... break
  - continue skips straight to the next round of the loop.
```

**Expected result**

With the inputs `What is RAG?`, `Thanks`, `exit`:

```text
You (type 'exit' to quit): You (type 'exit' to quit): You (type 'exit' to quit): Message #1: What is RAG?
Message #2: Thanks
Total characters: 18
```

**Solution:** [`bonus2.py`](../solutions/bonus2.py) with comments. Open it only when your own version works, or when you've been stuck for a long time.
