# Exercises for Topic 1: Advanced Python

[All topics](../../README.md)

**Sub-topics:** [1: Iterators and generators](../01_iterators_and_generators.md) · [2: Decorators](../02_decorators.md) · [3: Context managers](../03_context_managers.md) · [4: Type hints](../04_type_hints.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | A document pipeline with generators | [1](../01_iterators_and_generators.md) | [`ex1.py`](ex1.py) |
| Exercise 2 | Three decorators | [2](../02_decorators.md) | [`ex2.py`](ex2.py) |
| Exercise 3 | Steps, temporary files and a usage meter | [3](../03_context_managers.md) | [`ex3.py`](ex3.py) |
| Exercise 4 | Type hints and a tool registry | [4](../04_type_hints.md) | [`ex4.py`](ex4.py) |
| Bonus | A caching, rate-limited, streaming model | [1](../01_iterators_and_generators.md), [2](../02_decorators.md), [3](../03_context_managers.md) | [`bonus.py`](bonus.py) |

---

## Exercise 1: A document pipeline with generators

**File:** [`ex1.py`](ex1.py) · **Sub-topics:** [1](../01_iterators_and_generators.md)

Write four generators that clean, remove duplicates, cut and group, and connect them.

**The full task**

```text
Write four generator functions. None of them may build a full list of all documents.

  1. clean(lines)                   strips each line, and skips empty ones and comments
                                    (lines that start with #)
  2. without_duplicates(lines)      passes each text on only the first time it appears
                                    (compare in lower case, but pass on the original text)
  3. split_words(lines, size)       cuts each text into chunks of `size` words, joined with spaces
  4. batch_by_words(chunks, limit)  groups chunks into lists. All the chunks of one list together
                                    have at most `limit` words, because an embedding API only
                                    accepts so much text per request.

Then:
  1. Connect all four:
     batch_by_words(split_words(without_duplicates(clean(raw_lines)), 5), 12)
     Loop over it and print each batch with its number, starting at 1.
  2. Print the total number of chunks. Careful: the generator from step 1 is used up.
     Explain in a comment what you did about that.
  3. Prove that it's lazy: write a generator endless() that yields "doc 0", "doc 1", ...
     forever (while True). Send it through batch_by_words(..., 4) and print only the first
     two batches with next(). If your program hangs, one of your functions isn't lazy.
  4. Compare sys.getsizeof() of a list comprehension and a generator expression over
     range(100_000). Print both with a label.

Hints:
  - For without_duplicates, keep a set of what you've already seen.
  - For split_words: words = text.split(), then range(0, len(words), size).
  - For batch_by_words, remember the chunks of the current batch and how many words they have.
    Before you add a chunk, check whether it still fits.
  - The last batch comes after the for loop.
```

**Expected result**

- 7 chunks in 3 batches, with 2, 2 and 3 chunks.
- The endless generator prints two batches with two documents each, and the program ends.
- The generator expression needs about 200 bytes, the list about 800,000.

---

## Exercise 2: Three decorators

**File:** [`ex2.py`](ex2.py) · **Sub-topics:** [2](../02_decorators.md)

Write a decorator that logs, one that counts, and one that has a setting and replaces an error with a friendly answer.

**The full task**

```text
1. log_call
   Prints the function name and its arguments before the call, and the result after it:
       -> count_tokens args=('What is RAG?',) kwargs={}
       <- count_tokens returned 3
   Then returns the result.

2. count_calls
   Counts how often the function was called. The counter is stored on the wrapper itself:
       ask_model.calls   -> 0, 1, 2, ...

3. fallback(answer)
   A decorator WITH a setting. If the function raises a ConnectionError, it prints the name
   of the function and the error, and returns `answer` instead. So the user gets a friendly
   text and not a crash. Other errors (for example ValueError) must NOT be caught.

Then:
  1. Put @log_call on count_tokens below and call it once.
     Print count_tokens.__name__ and count_tokens.__doc__. Both must still be right.
  2. Put @count_calls on a function of your own, call it three times, and print the count.
  3. Put @fallback("Please try again in a minute.") on flaky_model and call it three times.
     It fails twice and then works.
  4. Write a function that always raises ValueError, use @fallback("never shown") on it, and
     show with try/except outside that the error still arrives.
  5. In a comment, write @fallback("Please try again in a minute.") above def flaky_model
     in the long form, without the @ sign.

Hints:
  - Start each decorator from the standard shape in the notes (section 7).
  - Functions can have attributes: wrapper.calls = 0 goes AFTER the wrapper is defined
    and before you return it.
  - fallback needs three layers: settings, function, arguments. The notes show this shape
    with retry (section 9).
```

**Expected result**

- count_tokens.__name__ is still "count_tokens", and the docstring is still there.
- Your counted function shows 3 calls.
- flaky_model returns your friendly text twice, and the real answer the third time.
- The ValueError isn't caught by the decorator. It arrives in your try/except outside.

---

## Exercise 3: Steps, temporary files and a usage meter

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [3](../03_context_managers.md)

Write two context managers with @contextmanager and one as a class, and show what happens when there's an error.

**The full task**

```text
1. step(name), written with @contextmanager
   Prints "start: <name>" at the beginning. At the end, prints
   "done: <name> (0.12s)" or, if there was an error, "FAILED: <name>".
   The error must be passed on, not swallowed.

2. temporary_file(text), written with @contextmanager
   Writes text to "temp_prompt.txt", gives the Path to the with block, and deletes the
   file afterwards in every case.

3. class UsageMeter with __enter__ and __exit__
   add(input_tokens, output_tokens)   adds to the totals
   cost                               a @property: input 3.00 and output 15.00 dollars
                                      per million tokens
   When the with block ends, it prints the number of calls, the tokens and the cost.

Then:
  1. Use step around a short time.sleep.
  2. Use step around code that raises a ValueError. Catch the error OUTSIDE the with block
     and show that "FAILED" was printed first.
  3. Use temporary_file, read the file inside the block, and show with path.exists()
     that it's gone afterwards. Do the same with an error inside the block.
  4. Use UsageMeter and add three calls: (1200, 300), (800, 150), (2500, 700).

Hints:
  - For "done" or "FAILED": try / except / else, with a bare `raise` in the except part.
  - path.unlink(missing_ok=True) deletes a file and doesn't complain if it isn't there.
  - __enter__ must return self, otherwise "as meter" is None.
  - The cost should come out as $0.0307 when you print 4 decimal places.
```

**Expected result**

- "done: ..." with a time for the first step, and "FAILED: ..." before your own message for the second.
- The temporary file is gone in both cases.
- The meter shows 3 calls, 4500 input tokens, 1150 output tokens and about $0.031.

---

## Exercise 4: Type hints and a tool registry

**File:** [`ex4.py`](ex4.py) · **Sub-topics:** [4](../04_type_hints.md)

Build a registry for tools with complete type hints, including a Protocol for the model.

**The full task**

```text
Every function in this file needs type hints for all arguments and the return value.

1. A registry for tools, as agent frameworks have it:
     TOOLS: dict[str, Callable[..., str]] = {}
     @tool                         registers the function under its name, returns it unchanged

2. describe_tools() -> list[dict[str, object]]
     For each tool: {"name": ..., "description": <docstring>, "parameters": {"city": "str"}}
     This is the information a model gets so that it can choose a tool.

3. run_tool(name, arguments) -> str
     Runs the tool with **arguments. If there's no such tool, or the arguments don't fit,
     return a helpful text starting with "Error:" instead of crashing. The model reads this
     text and can correct itself.

4. A Protocol called Model with one method:  choose_tool(self, question: str) -> tuple[str, dict]
   and a class KeywordModel that fits it WITHOUT inheriting from it. It returns
   ("get_weather", {"city": "Delhi"}) if "weather" is in the question, otherwise
   ("search_docs", {"query": question}).

5. answer(model: Model, question: str) -> str   asks the model for a tool and runs it.

Then:
  1. Register two tools: get_weather(city: str) and search_docs(query: str, limit: int = 3).
  2. Print describe_tools(), one tool per line.
  3. Print answer(...) for "How is the weather?" and "How many days of leave?".
  4. Print run_tool("delete_everything", {}) and run_tool("get_weather", {"town": "Delhi"}).
  5. Run mypy on this file and fix what it finds:  pip install mypy, then  mypy ex4.py

Hints:
  - A function's hints are in function.__annotations__, for example
    {"city": <class 'str'>, "return": <class 'str'>}. Leave out "return".
  - hint.__name__ gives "str" as text.
  - Wrong argument names raise a TypeError.
```

**Expected result**

- describe_tools() lists both tools with their descriptions and parameters.
- The weather question runs get_weather, the other one runs search_docs.
- Both wrong calls return a text that starts with "Error:". Nothing crashes.
- mypy ex4.py reports no errors.

---

## Bonus: A caching, rate-limited, streaming model

**File:** [`bonus.py`](bonus.py) · **Sub-topics:** [1](../01_iterators_and_generators.md), [2](../02_decorators.md), [3](../03_context_managers.md)

Combine a cache on disk, a limit on calls per second, a generator and a context manager.

**The full task**

```text
1. A decorator cache_to_file(path)
     Stores results in a JSON file, so that they survive a restart of the program.
     Key: the prompt. If the prompt is already in the file, the function isn't called.

2. A decorator rate_limit(calls, seconds)
     Allows at most `calls` calls in any period of `seconds`. If there are too many,
     it WAITS (time.sleep) until the next one is allowed.

3. A generator stream(text)
     Yields the text word by word.

4. A context manager collect_stats()
     Gives a dict to the with block, and prints it at the end:
     number of real model calls, number of cache hits, total time.

Then:
  1. Put both decorators on ask_model. Think about the order: a cache hit shouldn't count
     towards the rate limit. Write in a comment why your order is right.
  2. Ask the five questions below inside collect_stats() and stream each answer.
     There must be 3 real calls and 2 cache hits.
  3. Run the program a second time without deleting the file. Now there must be 0 real calls.
  4. Use rate_limit(calls=2, seconds=1) and show that the third real call had to wait.

Hints:
  - For the rate limit, keep a list of the times of the last calls. Remove the ones that are
    older than `seconds`. If there are still `calls` left, sleep until the oldest one expires.
  - time.monotonic() is the right clock for measuring periods.
  - Count hits and calls in a dict that the decorators and collect_stats can both reach.
```

**Expected result**

- First run: 3 real calls and 2 cache hits. Second run: 0 real calls and 5 cache hits.
- With 2 calls per second, the third real call waits for about a second.
