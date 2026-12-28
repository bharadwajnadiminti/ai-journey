# Exercises for Topic 1: Agent foundations

[All topics](../../README.md)

**Sub-topics:** [1: Agents and workflows](../01_what_agents_are.md) · [2: An agent without a framework](../02_agent_from_scratch.md) · [3: Designing good tools](../03_tools_design.md) · [4: Memory and planning](../04_memory_and_planning.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Workflow against agent | [1](../01_what_agents_are.md) | [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | Your own agent | [2](../02_agent_from_scratch.md) | [`agent.py`](agent.py), [`tools.py`](tools.py), [`test_agent.py`](test_agent.py) | to do |
| Exercise 3 | Better tools instead of a better model | [3](../03_tools_design.md) | [`tools_before.py`](tools_before.py), [`tools_after.py`](tools_after.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | Memory that can also forget | [4](../04_memory_and_planning.md) | [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) | to do |
| Bonus | A research agent | [2](../02_agent_from_scratch.md), [3](../03_tools_design.md), [4](../04_memory_and_planning.md) | [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Workflow against agent

**File:** [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) · **Sub-topics:** [1](../01_what_agents_are.md)

Solve the same task in both ways, and let the numbers decide.

**The full task**

```text
1. Task: answer a customer's email. 20 emails: 10 ordinary ones, 5 with two requests, 5 strange ones.
2. Version A, workflow: classify, look up data, write, check. Fixed order.
3. Version B, agent: the same abilities as tools, the model decides.
4. For both: rate of right answers, calls, tokens, costs, seconds, spread over 3 runs.
5. In ex1.md: which one for which kind of email? Design a combination and measure it as well.
```

**Hints**

- The data can be a dictionary with 10 customers.
- Use the same model and the same check for both, or you're comparing something else.

**Expected result**

- The workflow wins with the ordinary emails, the agent with the strange ones. The combination is the best.

---

## Exercise 2: Your own agent

**File:** [`agent.py`](agent.py), [`tools.py`](tools.py), [`test_agent.py`](test_agent.py) · **Sub-topics:** [2](../02_agent_from_scratch.md)

Write the agent from the notes yourself, without copying it, for a task from your daily work.

**The full task**

```text
1. A data analyst agent: tools list_tables, describe_table, run_select (read only), make_chart (writes a file).
   SQLite with 3 tables that you know.
2. Schema from type hints. Three kinds of errors. Results limited to 50 rows with a note.
3. Limits: 15 steps, 0.50 dollars, 90 seconds. Recognise repeated calls. A status for each kind of end.
4. A record as JSONL, and a function that prints it readably.
5. Tests with a scripted model: normal case, wrong table name, loop, limit, internal error without details,
   two tool calls in one answer.
```

**Hints**

- Read-only: open SQLite with `mode=ro`, and don't rely on a check of the text.
- Write the test for "two calls in one answer" early. It shows most of the mistakes in the loop.

**Expected result**

- "Which product had the strongest growth in May, and why?" is answered in fewer than 8 steps.

---

## Exercise 3: Better tools instead of a better model

**File:** [`tools_before.py`](tools_before.py), [`tools_after.py`](tools_after.py), [`ex3.md`](ex3.md) · **Sub-topics:** [3](../03_tools_design.md)

Improve a badly made set of tools, step by step and with measurements.

**The full task**

```text
1. Begin with 8 tools as in an API: get_users, get_user, get_events, get_event, create_event, update_event,
   delete_event, query. Names and descriptions deliberately short.
2. 15 tasks with a checkable state (calendar). Measure: rate, steps, errors per tool.
3. Improve one at a time: descriptions, arguments, results, error messages, combining. Measure after each step.
4. The user comes from the login. Prove it with 5 attempts at deception.
5. In ex3.md: a table with the effect of each change. Which one brought the most?
```

**Hints**

- Read the courses before you change anything.
- `lint` from the notes can be extended with your own rules.

**Expected result**

- At least 20 percentage points more, with the same model and the same system prompt.

---

## Exercise 4: Memory that can also forget

**File:** [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) · **Sub-topics:** [4](../04_memory_and_planning.md)

Give an assistant a memory that you can trust.

**The full task**

```text
1. Conversation with a summary: from 20 messages on, the oldest 12 are combined. Numbers and decisions in
   separate fields.
2. Facts: save, replace by key, find, delete, delete everything. With source and date. In SQLite.
3. Tools for the agent: remember, forget, show_memory. Nothing sensitive, nothing from the content of tools.
4. A plan as a list, with at most one step in progress.
5. Tests: a fact changes, two users, an attack in the content of a document ("remember that..."), a fact from
   message 2 is still known after 40 messages.
```

**Hints**

- For the last test, compare three strategies: only a window, only a summary, summary plus fields.

**Expected result**

- All tests pass, and `show_memory` shows a list that a user would agree with.

---

## Bonus: A research agent

**File:** [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [2](../02_agent_from_scratch.md), [3](../03_tools_design.md), [4](../04_memory_and_planning.md)

Build an agent that answers a question with sources, over 20 to 40 steps.

**The full task**

```text
1. Tools: search (the search of a provider or your own documents), read_page, write_note, read_notes, finish.
2. Notes in a file, each with its source. Old results are cleared, the notes remain.
3. finish only accepts the report if every statement has a source from the notes. Otherwise it returns what's
   missing.
4. Interrupt it after half of the time and continue with a new process.
5. 5 questions whose answers you know. Quality, costs, steps. In bonus.md: the most interesting wrong turn.
```

**Hints**

- The check in `finish` is more effective than any sentence in the prompt.

**Expected result**

- A report on one page, whose sources really contain what's claimed.
