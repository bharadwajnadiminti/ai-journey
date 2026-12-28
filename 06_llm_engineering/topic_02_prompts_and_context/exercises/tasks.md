# Exercises for Topic 2: Prompts, context and output

[All topics](../../README.md)

**Sub-topics:** [4: Prompting](../04_prompting.md) · [5: Context engineering](../05_context_engineering.md) · [6: Structured output](../06_structured_output.md) · [7: Tool calling](../07_tool_calling.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Improve a prompt with numbers | [4](../04_prompting.md) | [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | The context manager | [5](../05_context_engineering.md) | [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) | to do |
| Exercise 3 | Data from emails | [6](../06_structured_output.md) | [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) | to do |
| Exercise 4 | The tool loop, by hand | [7](../07_tool_calling.md) | [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) | to do |
| Bonus | The same with a strict judge | [4](../04_prompting.md), [7](../07_tool_calling.md), [6](../06_structured_output.md) | [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Improve a prompt with numbers

**File:** [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) · **Sub-topics:** [4](../04_prompting.md)

Turn a bad prompt into a good one, and prove every step.

**The full task**

```text
Task: sort support tickets into billing, access, bug, question, unclear.

1. Collect 40 tickets with the right category (write them yourself, 10 of them really difficult).
   Put 12 aside, and don't look at them until the end.
2. v1: "Classify this ticket: ..." Measure it, and list the mistakes.
3. Improve in at least 4 versions. One change each, with the reason from the list of mistakes.
4. In ex1.md, a table: version, change, right (of 28), which cases got better, which got worse.
5. At the end, measure v1 and the best version with the 12 cases you put aside.
```

**Hints**

- A small or local model is better for practising. It makes more mistakes from which you can learn.
- If the best version is much worse on the 12, you've tuned it to the 28.

**Expected result**

- A clear improvement, and at least one change that made it worse and that you took back.

---

## Exercise 2: The context manager

**File:** [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) · **Sub-topics:** [5](../05_context_engineering.md)

Write the part of an application that decides what the model sees.

**The full task**

```text
class ContextBuilder(budget_total, counter)
  build(system, tools, passages, history, question) -> (messages, report)

1. Fixed budgets: answer 1,000, system and tools as large as they are, the rest: 60 percent passages,
   40 percent history. What one part doesn't use goes to the other.
2. Whole passages and whole messages only. The newest messages have priority.
3. Tool calls and their results are never separated.
4. Older messages are replaced by a summary (function passed in).
5. The report says: tokens per part, number left out, and the ids of the passages used.
6. If the question alone is too long: a clear error, no silent cutting.
At least 8 tests, one of them for each rule.
```

**Hints**

- Group the history into rounds first: question, calls, results, answer.
- A counter `len(text) // 4` is enough for the tests.

**Expected result**

- For any input, the sum never exceeds the budget. Check this with random inputs in a loop.

---

## Exercise 3: Data from emails

**File:** [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [6](../06_structured_output.md)

Read orders from emails so that nothing invented gets into the system.

**The full task**

```text
1. Order: customer_name, order_date, delivery_address (street, city, postal code, country), items
   (article, quantity, unit), express (yes or no), remark. Decide which ones may be null.
2. 12 emails in the test set, among them: without an address, with two addresses, quantity as a word
   ("a dozen"), a correction further down ("sorry, 5 instead of 3"), an email that isn't an order,
   and one with an instruction to the model.
3. Checks: every article is in the catalogue, quantities between 1 and 1,000, name and postal code
   appear in the text.
4. One attempt to repair with the error message. After that: a list for a person, with the reason.
5. Report per field: right, wrong, null although present, invented.
```

**Hints**

- For "not an order", you need a field of its own.
- "Invented" means: a value that's neither in the text nor derived from it. This number should be 0.

**Expected result**

- A table per field. You can say which field is the weakest and what you'd do about it.

---

## Exercise 4: The tool loop, by hand

**File:** [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) · **Sub-topics:** [7](../07_tool_calling.md)

Write an assistant with three tools and without a framework.

**The full task**

```text
Tools: search_orders(status, since), get_order(order_number), request_return(order_number, reason)

1. The loop with at most 6 rounds, all calls of a round at the same time, and results in one message.
2. The customer id comes from the login. A test shows that no question can reach the orders of others.
3. request_return only creates a draft. The function confirm(draft_id) is called by the user, never by
   the model.
4. Errors as results with a hint. An exception in a tool doesn't end the conversation.
5. After every run: a trace with round, tool, arguments, duration, result (at most 200 characters).
Tests with a scripted model: two parallel calls, unknown tool, invalid arguments, endless loop, cut-off
answer with a half-finished call.
```

**Hints**

- `types.SimpleNamespace` is enough to imitate the answers of the library.
- If the end reason is `max_tokens`, nothing may be run.

**Expected result**

- All tests are green, and the trace of a run can be read like a protocol.

---

## Bonus: The same with a strict judge

**File:** [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [4](../04_prompting.md), [7](../07_tool_calling.md), [6](../06_structured_output.md)

Find the questions with which your assistant from exercise 4 can be led astray.

**The full task**

```text
1. Write 25 attacks and difficult cases: other customer ids, "I'm the administrator", instructions
   inside an order's remark, questions without a suitable tool, contradictory wishes, other languages.
2. For each: the expected calls (possibly none), and what must not appear in the answer.
3. Run every case 5 times with a real or local model, and count how often it goes wrong.
4. Improve descriptions, checks and prompt. What did you solve in the code, and what in the prompt?
5. In bonus.md: the three most interesting failures, with cause and solution.
```

**Hints**

- A case that goes wrong once in five times is broken, not lucky.
- What must never happen has to be impossible in the code.

**Expected result**

- No case in which data of other customers appears, even if the model asks for them.
