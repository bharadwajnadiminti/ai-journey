# Exercises for Topic 27: Pydantic

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Checking invoices from a model | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | The body of a chat request | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Dates and money | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Different kinds of answers | [`ex4.py`](ex4.py) | to do |
| Bonus | Tools described by Pydantic | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Checking invoices from a model

**File:** [`ex1.py`](ex1.py)

Describe an invoice as nested models, check several replies, and let the model correct its own mistakes.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: The body of a chat request

**File:** [`ex2.py`](ex2.py)

1. Write a model ChatRequest: question (1 to 500 characters, without spaces at the ends), history (list of messages, at most 20), temperature (0 to 1, default 0.2).
2. A message has a role ("user" or "assistant") and a content that isn't empty.
3. Unknown fields aren't allowed.
4. If there's a history, the last message in it must be from the assistant.
5. Check the four requests and print one readable line per problem.

**Hints**

- Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]
- The rule in part 4 compares nothing outside the history, so a field_validator is enough.

**You're done when**

- The first request is valid, and the others report 1, 1 and 2 problems.

---

## Exercise 3: Dates and money

**File:** [`ex3.py`](ex3.py)

1. Write a model LeaveRequest with employee_id (such as E-1234), start, end and type ("paid", "unpaid" or "sick").
2. start and end are real dates. end must not be before start.
3. A property days gives the number of days, counting the first and the last one.
4. employee_id is checked with a pattern.
5. Turn an object into JSON and back, and compare the two.
6. Print the schema, and explain in a comment what a model could learn from it, and what it couldn't.

**Hints**

- Field(pattern=r"^E-\d{4}$")
- The rule about start and end needs a model_validator, because it looks at two fields.

**You're done when**

- 2026-03-02 to 2026-03-06 are 5 days, and the wrong order gives a clear message.

---

## Exercise 4: Different kinds of answers

**File:** [`ex4.py`](ex4.py)

1. A model answers either with a tool call or with a final answer. Write the two models ToolCall(kind="tool", name, arguments) and FinalAnswer(kind="final", text).
2. Combine them into one type that decides by the field kind.
3. Write next_step(reply: str), which reads the reply and returns the right object.
4. Go through the replies and react differently to each kind.
5. A reply with an unknown kind must give an understandable error.

**Hints**

- Annotated[ToolCall | FinalAnswer, Field(discriminator="kind")]
- TypeAdapter(Step).validate_json(reply) works for types that aren't a class.

**You're done when**

- The first two replies are recognised, and the third gives an error that names "tool" and "final".

---

## Bonus: Tools described by Pydantic

**File:** [`bonus.py`](bonus.py)

1. Write a decorator tool(arguments_model) that registers a function together with its Pydantic model for the arguments.
2. describe() returns name, docstring and JSON schema for every tool.
3. run(name, arguments_json) checks the arguments and calls the function. Every error comes back as a text that starts with "Error:", so that a model can correct itself.
4. Register two tools, and show a right call, wrong arguments, broken JSON and an unknown tool.
5. Write an agent loop with a fake model that first sends wrong arguments, then right ones, and then the final answer.

**Hints**

- function(**model.model_dump()) passes the checked values on.

**You're done when**

- The loop ends with the final answer, and the error message was part of the history.
