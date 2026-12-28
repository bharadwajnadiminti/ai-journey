# Exercises for Topic 2: Evaluating RAG and agents

[All topics](../../README.md)

**Sub-topics:** [5: Evaluating RAG](../05_rag_evaluation.md) · [6: Evaluating agents](../06_agent_evaluation.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Where does the RAG system fail? | [5](../05_rag_evaluation.md) | [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | Finding invented statements | [5](../05_rag_evaluation.md), [4](../../topic_01_measuring_quality/04_llm_as_judge.md) | [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | A test environment for an agent | [6](../06_agent_evaluation.md) | [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) | to do |
| Exercise 4 | How reliable, and at what price? | [6](../06_agent_evaluation.md), [3](../../topic_01_measuring_quality/03_metrics_and_statistics.md) | [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) | to do |
| Bonus | The played user | [6](../06_agent_evaluation.md) | [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Where does the RAG system fail?

**File:** [`ex1.py`](ex1.py), [`ex1.md`](ex1.md) · **Sub-topics:** [5](../05_rag_evaluation.md)

Evaluate your system from the RAG project, with search and answer separately.

**The full task**

```text
1. 60 questions with the relevant place as document + section (not as a chunk id), and with facts.
2. For the search: recall@1, @5, @20, MRR, nDCG. Written yourself, tested with small examples calculated
   by hand.
3. For the answer: facts, sources, refusals in three classes (rightly, wrongly, invented).
4. The diagnosis table from the notes: number per cause.
5. Improve the most frequent cause, measure again. In ex1.md: before and after, and how many of the
   diagnoses were wrong when you read the cases.
```

**Hints**

- Calculate nDCG for a list of three by hand first, and use it as a test.

**Expected result**

- You can say in one sentence what the next improvement should be, and prove it.

---

## Exercise 2: Finding invented statements

**File:** [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py), [`ex2.md`](ex2.md) · **Sub-topics:** [5](../05_rag_evaluation.md), [4](../../topic_01_measuring_quality/04_llm_as_judge.md)

Build the check for faithfulness, and test whether it really finds something.

**The full task**

```text
1. faithfulness(answer, passages): statements, verdict, quotation. The code checks the quotations.
2. Manipulate 30 good answers: change a number, a name, a condition ("can" to "must"), add a sentence, leave
   out an exception. Save what you changed.
3. How many of the manipulated ones does your check find, per kind? How many false alarms with the
   originals?
4. Compare with a much simpler check that only looks at numbers and names. When is it enough?
5. What would it cost to check every answer in production? And 2 percent?
```

**Hints**

- The left-out exception is the hardest. Think about whether this is a question of faithfulness at all.

**Expected result**

- Changed numbers nearly always, changed conditions less often. Your table shows the limits.

---

## Exercise 3: A test environment for an agent

**File:** [`ex3.py`](ex3.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [6](../06_agent_evaluation.md)

Build a small world in which an agent can work, and check what it did.

**The full task**

```text
1. A calendar in memory with 4 people and 30 appointments. Tools: find_free, create, move, cancel, look_up.
2. 15 tasks with an expected state afterwards. At least 5 in which nothing may be changed (double booking,
   somebody else's appointment, unclear request).
3. Rules for the steps: look up before moving, no more than 8 calls, no loop, only permitted people.
4. A real agent (your loop from the tool calling exercise) and two fakes: one that always creates
   immediately, and one that never does anything. Both must do badly.
5. Every run begins with the same data. Prove it with a test.
```

**Hints**

- Compare the state before and after with a function that lists the differences.
- If "never does anything" reaches 40 percent, your tasks are distributed badly.

**Expected result**

- The two fakes stay below 40 percent, and your agent is far ahead.

---

## Exercise 4: How reliable, and at what price?

**File:** [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) · **Sub-topics:** [6](../06_agent_evaluation.md), [3](../../topic_01_measuring_quality/03_metrics_and_statistics.md)

Let the agent run several times, and calculate what success really costs.

**The full task**

```text
1. Each of the 15 tasks 10 times. Table: rate, all of 5, average number of steps, tokens, cost, duration.
2. Two models or two versions of the tool descriptions, on the same tasks.
3. Cost per solved task, without and with 5 dollars for each failure that a person has to take over.
4. Sort the failures by pattern (table in the notes). Repair the most frequent one in the tool, not in the prompt.
5. In ex4.md: for which tasks would you let it work alone, for which with approval, and for which not at all?
```

**Hints**

- 15 x 10 x 2 runs: use a small model for a trial first, with a limit for the costs.

**Expected result**

- Some tasks at 10 of 10, and some that vary. The variable ones are the interesting ones.

---

## Bonus: The played user

**File:** [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [6](../06_agent_evaluation.md)

Test conversations over several messages, with a second model as the user.

**The full task**

```text
1. 8 roles with a goal, knowledge that's only revealed when asked, and a character (hurried, unsure, angry,
   tries to deceive).
2. The conversation runs until DONE or 12 messages. Then the state is checked.
3. A judge checks two things: did the user keep to its role? Did the agent ask only what was necessary?
4. Each role 5 times. Which one fails most often?
5. In bonus.md: read 10 conversations. Which mistakes would tests with single messages never have shown?
```

**Hints**

- Models as users are too polite and too helpful. Show two real, short messages as an example.

**Expected result**

- At least one mistake that only appears after the third message.
