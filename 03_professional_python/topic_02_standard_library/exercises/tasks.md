# Exercises for Topic 2: Standard library

[All topics](../../README.md)

**Sub-topics:** [5: collections, itertools and functools](../05_collections_itertools_functools.md) · [6: Regular expressions](../06_regular_expressions.md) · [7: Dates and time zones](../07_dates_and_time_zones.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File |
|---|---|---|---|
| Exercise 1 | The last messages of every chat | [5](../05_collections_itertools_functools.md) | [`ex1.py`](ex1.py) |
| Exercise 2 | A plan for experiments | [5](../05_collections_itertools_functools.md) | [`ex2.py`](ex2.py) |
| Exercise 3 | Extend the redaction | [6](../06_regular_expressions.md) | [`ex3.py`](ex3.py) |
| Exercise 4 | Working hours | [7](../07_dates_and_time_zones.md) | [`ex4.py`](ex4.py) |
| Bonus | From the raw log to a report per hour | [5](../05_collections_itertools_functools.md), [6](../06_regular_expressions.md), [7](../07_dates_and_time_zones.md) | [`bonus.py`](bonus.py) |

---

## Exercise 1: The last messages of every chat

**File:** [`ex1.py`](ex1.py) · **Sub-topics:** [5](../05_collections_itertools_functools.md)

1. Each message belongs to a chat. Keep only the last 3 messages per chat.
2. Use a defaultdict in which every value is a deque with maxlen=3.
3. Count with a Counter how many messages each chat had in total.
4. Print for each chat: "a: 5 messages, last: m5, m7, m8".

**Hints**

- defaultdict needs a function without arguments: lambda: deque(maxlen=3)

**Expected result**

- Chat b shows 2 messages, chat a shows 5.

---

## Exercise 2: A plan for experiments

**File:** [`ex2.py`](ex2.py) · **Sub-topics:** [5](../05_collections_itertools_functools.md)

1. Create all the combinations of the models, temperatures and prompts with product.
2. Turn each one into a dict with the keys model, temperature and prompt.
3. Split them into batches of 5 and print the number and the size of each batch.
4. Skip combinations with "large" and temperature 1.0, because they're too expensive.
5. Before you do anything, print how many calls this makes with 200 questions.

**Hints**

- itertools.batched exists since Python 3.12.
- enumerate(..., start=1) numbers the batches.

**Expected result**

- 10 combinations are left, in 2 batches, which makes 2000 calls.

---

## Exercise 3: Extend the redaction

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [6](../06_regular_expressions.md)

1. Write redact(text), which replaces e-mail addresses with [EMAIL] and phone numbers with ten digits with [PHONE].
2. Add Indian PAN numbers (5 letters, 4 digits, 1 letter) as [PAN], and dates such as 22/12/2026 as [DATE].
3. Write at least 6 test cases as pairs of input and expected output. In 2 of them, NOTHING may be replaced.
4. Print for each case whether it's right.

**Hints**

- \b at both ends prevents matches in the middle of a longer number.
- In what order do the rules have to run so that they don't disturb each other?

**Expected result**

- All 6 cases are right, including an order number with 12 digits that stays as it is.

---

## Exercise 4: Working hours

**File:** [`ex4.py`](ex4.py) · **Sub-topics:** [7](../07_dates_and_time_zones.md)

1. The times are in UTC. Count how many of them are between 9:00 (included) and 18:00 (not included) in India.
2. Count how many are at a weekend in India.
3. Print for each one: UTC, India, and "office hours", "outside" or "weekend".

**Hints**

- datetime.fromisoformat, astimezone, .hour, .weekday()
- weekday() gives 0 for Monday and 5 for Saturday.

**Expected result**

- 2 are within working hours on a weekday, and 2 are at a weekend.

---

## Bonus: From the raw log to a report per hour

**File:** [`bonus.py`](bonus.py) · **Sub-topics:** [5](../05_collections_itertools_functools.md), [6](../06_regular_expressions.md), [7](../07_dates_and_time_zones.md)

1. Write ONE pattern with named groups for time, level, model and seconds. The seconds are missing in some lines.
2. Collect the lines that don't fit in a list, and print them.
3. Convert each time from UTC to India, and count the requests per full hour with a Counter.
4. Print one line per hour with a bar, for example "14:00 ###". Hours without a request between the first and the last one also appear, without a bar.
5. Collect the seconds per model in a defaultdict(list), and print the average for each model.
6. Print the busiest hour.

**Hints**

- An optional part: (?: took (?P<seconds>[\d.]+)s)?
- datetime.fromisoformat understands the Z at the end since Python 3.11.
- local.replace(minute=0, second=0, microsecond=0) gives the full hour. Go from the first to the last one with timedelta(hours=1).

**Expected result**

- 5 lines are read and 1 doesn't fit.
- There are 4 hours, from 14:00 to 17:00, and one of them has no bar. The busiest one is 14:00 with 3 requests.
- The average is 1.0 s for small and 2.5 s for large.
