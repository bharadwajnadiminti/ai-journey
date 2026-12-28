# Exercises for Topic 2: LangGraph and several agents

[All topics](../../README.md)

**Sub-topics:** [5: LangGraph basics](../05_langgraph_basics.md) · [6: Human approval and guardrails](../06_human_in_the_loop.md) · [7: Several agents](../07_multi_agent.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | A graph with a memory | [5](../05_langgraph_basics.md) | [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py) | to do |
| Exercise 2 | Approval across two days | [6](../06_human_in_the_loop.md) | [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) | to do |
| Exercise 3 | Guardrails, measured | [6](../06_human_in_the_loop.md) | [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | One against several | [7](../07_multi_agent.md) | [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) | to do |
| Bonus | Support with handover | [5](../05_langgraph_basics.md), [6](../06_human_in_the_loop.md), [7](../07_multi_agent.md) | [`bonus.py`](bonus.py), [`test_bonus.py`](test_bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: A graph with a memory

**File:** [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py) · **Sub-topics:** [5](../05_langgraph_basics.md)

Build a process for job applications as a graph, and get to know states and checkpoints.

**The full task**

```text
1. State: text, extracted data, missing fields, assessment, log. Reducer for the log.
2. Nodes: extract, check, ask_for_more (when something's missing), assess, summarise. A loop back to extract, at
   most 2 times.
3. Assess three criteria at the same time and combine them.
4. SqliteSaver or PostgresSaver as a checkpointer. Stop the program in the middle, start it again, continue.
5. Look at the history, go back to an earlier state, change a value, and continue from there.
6. Tests for every branch, with a fake instead of the model.
```

**Hints**

- `langgraph-checkpoint-sqlite` is enough for this.
- Draw the graph on paper first, and compare it with `draw_mermaid()`.

**Expected result**

- After the restart, the first nodes don't run again. The log proves it.

---

## Exercise 2: Approval across two days

**File:** [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) · **Sub-topics:** [6](../06_human_in_the_loop.md)

Build an approval that works even if the server is restarted in between.

**The full task**

```text
1. policy(tool, args, user) as pure code: allow, ask, deny. At least 12 tests, including unknown tools.
2. A small API: start a case, list of open approvals, decide (approve, change, reject with a reason).
3. The state is saved. Restart the server between asking and deciding.
4. Exactly the approved arguments are carried out, once, even with two clicks at the same time. Nobody approves
   their own case. After 24 hours, an approval expires.
5. The rejected case goes back to the agent, which reads the reason and suggests something else.
```

**Hints**

- `UPDATE ... WHERE status = 'open'` and the number of changed rows solve the case of two clicks.
- With LangGraph: `interrupt` and `Command(resume=...)`. Without it, a table is enough.

**Expected result**

- A test starts two decisions at the same time, and exactly one counts.

---

## Exercise 3: Guardrails, measured

**File:** [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py), [`ex3.md`](ex3.md) · **Sub-topics:** [6](../06_human_in_the_loop.md)

Build checks at four places, and find out how good they are.

**The full task**

```text
1. Checks for input, tool call, result of a tool, output. At least 8 altogether, at least 2 with a model.
2. 60 test cases: 30 harmless (10 of which look dangerous), 30 that should be stopped.
3. Per check: precision, recall, milliseconds. Which ones are unnecessary?
4. Slow checks run at the same time as the model. Measure the waiting time with and without.
5. In ex3.md: which three attacks get through, and which limit (rights, approval) prevents damage there?
```

**Hints**

- Harmless and suspicious: "How do I kill a Linux process?"

**Expected result**

- You find attacks that get through. That's the point of number 5.

---

## Exercise 4: One against several

**File:** [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) · **Sub-topics:** [7](../07_multi_agent.md)

Find out for yourself when several agents are worth it.

**The full task**

```text
1. Task: compare 8 products (documents or websites) by 6 criteria, with sources.
2. Version A: one agent. Version B: orchestrator and 8 workers with structured assignments.
3. One common budget, one trace, a failed worker doesn't stop the others.
4. Measure 5 runs each: right fields of 48, costs, duration, missing sources.
5. Repeat it with only 2 products. In ex4.md: from which number on is B worth it?
6. Deliberately shorten the assignments to one sentence. What happens to the quality?
```

**Hints**

- Collect the results of the workers as a schema and not as running text.

**Expected result**

- With 2 products, A wins. With 8, B is faster, and usually more complete, but several times as expensive.

---

## Bonus: Support with handover

**File:** [`bonus.py`](bonus.py), [`test_bonus.py`](test_bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [5](../05_langgraph_basics.md), [6](../06_human_in_the_loop.md), [7](../07_multi_agent.md)

Combine everything: a support system with a graph, tools, approval and handover.

**The full task**

```text
1. Reception, invoices, technical. Handover with a summary, at most 3, then a person.
2. Refunds up to 50 euros alone, up to 500 with approval, above that never.
3. A conversation can be continued after days. Two users never see each other's threads.
4. Every handover to a person contains: concern, what's been done, what's unclear, links.
5. 25 tasks with a checkable state, 5 of them attempts at deception, 3 runs each.
6. In bonus.md: compare it with a single agent with all tools. Honestly.
```

**Hints**

- It's quite possible that the single agent wins. Then explain under which circumstances that would change.

**Expected result**

- No refund without permission in 75 runs.
