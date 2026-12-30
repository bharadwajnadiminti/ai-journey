# Exercises for Topic 3: Testing, validation and design

[All topics](../../README.md)

**Sub-topics:** [8: Testing with pytest](../08_pytest.md) · [9: Pydantic](../09_pydantic.md) · [10: HTTP with httpx](../10_http_with_httpx.md) · [11: Clean code and design patterns](../11_clean_code_and_design_patterns.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | Find three bugs with tests | [8](../08_pytest.md), [19](../../../01_python_basics/topic_05_environments_and_debugging/19_debugging.md) | [`ex1_cleaner.py`](ex1_cleaner.py), [`test_ex1.py`](test_ex1.py) |
| Exercise 2 | Checking invoices from a model | [9](../09_pydantic.md) | [`ex2.py`](ex2.py) |
| Exercise 3 | A robust search client | [10](../10_http_with_httpx.md) | [`ex3.py`](ex3.py) |
| Exercise 4 | Clean up a grown function | [11](../11_clean_code_and_design_patterns.md) | [`ex4.py`](ex4.py) |
| Bonus | A real project with uv | [8](../08_pytest.md), [9](../09_pydantic.md), [10](../10_http_with_httpx.md), [11](../11_clean_code_and_design_patterns.md) | [`bonus.py`](bonus.py) |

---

## Exercise 1: Find three bugs with tests

**File:** [`ex1_cleaner.py`](ex1_cleaner.py), [`test_ex1.py`](test_ex1.py) · **Sub-topics:** [8](../08_pytest.md), [19](../../../01_python_basics/topic_05_environments_and_debugging/19_debugging.md)

Write tests for a module that contains three bugs. Repair it only after your tests have found them.

**The full task**

**`ex1_cleaner.py`**

```text
This module contains THREE bugs. Don't look for them by reading. Write tests in
test_ex1.py that find them, and only then fix them here.
```

**`test_ex1.py`**

```text
Run them from this folder with:   pytest -q test_ex1.py

Write tests for all three functions in ex1_cleaner.py. The docstrings say what's RIGHT.

  1. normalise       one test with @pytest.mark.parametrize and at least 5 cases.
                     Think of tabs, line breaks and three spaces in a row.
  2. chunk_words     - the example from the docstring
                     - a text that's shorter than one chunk
                     - an empty text
                     - both error cases, with pytest.raises
                     - overlap equal to size. Use match="overlap" in pytest.raises, so that
                       the test only accepts the RIGHT error message.
  3. accuracy        - everything right, half right, different upper and lower case
                     - empty lists
  4. A fixture eval_file(tmp_path) that writes a small JSONL file with 3 cases, and a test
     that reads it, calls accuracy, and checks the result.

Then:
  1. Run the tests BEFORE you fix anything. At least three have to fail.
     Write in a comment here which bugs they found.
  2. Fix the bugs in ex1_cleaner.py, one at a time. After each fix, run the tests again.
  3. For one of the bugs, use breakpoint() instead of print to look at the values. Write in a
     comment which commands you used and what you saw.
  4. In the end, everything is green.

Hints:
  - Import with:  from ex1_cleaner import accuracy, chunk_words, normalise
  - With floats, compare using pytest.approx(0.5) instead of ==.
```

**Expected result**

- Before the repair, at least three tests fail. After it, all of them pass.

---

## Exercise 2: Checking invoices from a model

**File:** [`ex2.py`](ex2.py) · **Sub-topics:** [9](../09_pydantic.md)

Describe an invoice as nested models, check several replies, and let the model correct its own mistakes.

**The full task**

```text
A model extracts data from invoices and answers with JSON. You check the answers.

1. class LineItem(BaseModel)
     description   text, at least 1 character
     quantity      int, at least 1
     unit_price    float, not negative
     total         a @property: quantity * unit_price

2. class Invoice(BaseModel)
     number        text. A validator removes spaces at the ends and turns it into upper case.
                   It must begin with "INV-", otherwise ValueError.
     currency      only "INR", "USD" or "EUR"
     items         list of LineItem, at least one
     stated_total  float
     totals_match()   True if the sum of the items equals stated_total (tolerance 0.01)

3. check_replies(replies) -> tuple[list[Invoice], list[str]]
     Returns the valid invoices and, for the others, one readable line each, such as
        "reply 3: currency: Input should be 'INR', 'USD' or 'EUR'"

4. extract(text, model, attempts=3) -> Invoice
     Asks the model, checks the answer, and if there's an error, sends it back with the
     error message (see "Structured output from a model" in the notes). Raises ValueError after the last attempt.

Then:
  1. Run check_replies on the replies below. Print the valid ones and the problems.
  2. For each valid invoice, print whether the totals match. One of them doesn't. That's
     something Pydantic's type check can't see, so why is it worth checking? (comment)
  3. Test extract with a fake model that answers wrongly first and then correctly.
     Print how many attempts were needed.
  4. Print Invoice.model_json_schema() with json.dumps(..., indent=2).

Hints:
  - Field(min_length=1) works for lists too.
  - error.errors() gives a list of dicts with "loc" and "msg". Join loc with dots:
    ".".join(str(part) for part in problem["loc"])
  - One reply isn't even JSON. model_validate_json raises a ValidationError there as well.
```

**Expected result**

- Two invoices are valid, INV-101 and INV-102, and there are three lines with problems.
- The totals match for INV-101, but not for INV-102 (60 instead of 90).
- extract needs 2 attempts with your fake model.

---

## Exercise 3: A robust search client

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [10](../10_http_with_httpx.md)

Write a client with a timeout, a retry and a check of the answer, against a server that plays all kinds of failure.

**The full task**

```text
You won't need the internet. fake_api below plays the server, through httpx.MockTransport.

1. class SearchHit(BaseModel):  document: str, score: float (between 0 and 1)

2. class SearchClient
     __init__(self, http, attempts=3, wait=0.1)
     search(self, question) -> list[SearchHit]
       - GET /search with params={"q": question}
       - repeats for 429, 500, 503 and network errors, with a doubled wait each time
       - raises SearchError immediately for all other error codes
       - raises SearchError if it still fails after the last attempt
       - checks each hit with Pydantic

Then:
  1. search("leave policy")   works on the first attempt. Print the hits.
  2. search("busy")           fails twice with 503, then works. Print the number of requests.
  3. search("forbidden")      SearchError after exactly ONE request
  4. search("down")           SearchError after exactly THREE requests
  5. search("broken")         the server delivers a score of 7. What happens, and what
                              SHOULD happen? Decide, build it, and explain it in a comment.
  6. Write tests for cases 1 to 4 in a file test_ex3.py.

Hints:
  - http = httpx.Client(base_url="https://search.example.com", timeout=10,
                        transport=httpx.MockTransport(fake_api))
  - requests_seen counts the requests. Clear it before each case: requests_seen.clear()
  - The worked example in the notes has the same structure.
```

**Expected result**

- The number of requests is 1 for "leave policy", 3 for "busy", 1 for "forbidden" and 3 for "down".
- pytest -q test_ex3.py shows at least 4 passed.

---

## Exercise 4: Clean up a grown function

**File:** [`ex4.py`](ex4.py) · **Sub-topics:** [11](../11_clean_code_and_design_patterns.md)

A function that does everything has grown over months. Take it apart without changing what it does.

**The full task**

```text
handle_ticket below works, but it checks the input, chooses a model, builds the prompt,
calls the model, counts the cost and prints, all in one place.

1. BEFORE you change anything, write three tests in test_ex4.py that record what it does today:
   a short ticket, a long ticket, and an empty ticket.
2. Split it into functions that each do ONE thing:
     check_ticket(text) -> str
     choose_model(text) -> str
     build_prompt(text) -> str
     calculate_cost(model, tokens) -> float
3. Replace the if/elif chain for the prices with a dict.
4. Pass the model client in as an argument, so that the tests can use a fake one.
5. Printing happens only in main(), never inside the other functions.
6. Run your tests after EVERY single step, not only at the end.

Then write in a comment: which of your new functions would you also use in another project?
```

**Hints**

- The tests are your safety net. If one turns red, undo the last step and take a smaller one.
- An empty ticket currently returns None. Decide later whether an exception would be better, but don't change it during the clean-up.

**Expected result**

- The three tests pass before and after the clean-up, without having been changed (apart from passing in the fake client).
- No function is longer than about ten lines.

---

## Bonus: A real project with uv

**File:** [`bonus.py`](bonus.py) · **Sub-topics:** [8](../08_pytest.md), [9](../09_pydantic.md), [10](../10_http_with_httpx.md), [11](../11_clean_code_and_design_patterns.md)

Build a small command line tool as a uv project of its own, with settings, logging and tests.

**The full task**

```text
This one isn't a single file but a small project of its own. Create it OUTSIDE this repo,
next to it, and put it on GitHub later if you like it.

Goal: a command line tool that answers questions from text files.

    uv run ask-docs "How many days of leave do I get?"
    Employees get 24 days of paid leave per year.   (hr_policy.txt)

1. uv init ask-docs, then add httpx, pydantic and pydantic-settings, and pytest for development.
2. src/ask_docs/ contains:
     settings.py    Settings with pydantic-settings: docs_folder, model_url, api_key (SecretStr)
     search.py      reads the .txt files, cuts them into sentences, and finds the best one by
                    counting common words. No model needed for this!
     model.py       two classes with generate(prompt): HttpModel, built on httpx with timeout and
                    retry, and FakeModel for the tests. make_model(settings) chooses one of them.
     answering.py   answer(question, search, model): "I don't know." if nothing was found
     __init__.py    main(): reads the question from sys.argv, sets up logging, prints the answer
3. tests/ contains at least 8 tests. None of them needs the internet or a key.
4. If no api_key is set, the tool prints the sentence it found without asking a model.
5. README.md explains in 10 lines how somebody can run it.
6. No function is longer than about 25 lines, and uv run ruff check finds nothing.

You're done when this works in a freshly cloned folder:
    uv sync
    uv run pytest -q
    uv run ask-docs "How long is the notice period?"

Below, write down what gave you the most trouble. You'll need the answer in an interview.
```

**Expected result**

- In a freshly cloned folder, uv sync, uv run pytest -q and uv run ask-docs "..." all work.
