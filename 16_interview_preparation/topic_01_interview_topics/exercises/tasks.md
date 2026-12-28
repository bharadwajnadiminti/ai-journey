# Exercises for Topic 1: Preparing for interviews

[All topics](../../README.md)

**Sub-topics:** [1: How AI Engineer interviews work](../01_ai_engineer_interviews.md) · [2: Question bank: LLMs, RAG, agents and evals](../02_ai_question_bank.md) · [3: Question bank: backend, data and cloud](../03_backend_question_bank.md) · [4: Talking about projects and behaviour](../04_project_and_behavioural.md) · [5: Product thinking for AI Engineers](../05_product_thinking.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | The question that you're afraid of | [2](../02_ai_question_bank.md), [3](../03_backend_question_bank.md) | [`answers.md`](answers.md), [`cards.py`](cards.py), [`test_ex1.py`](test_ex1.py) | to do |
| Exercise 2 | Your stories | [4](../04_project_and_behavioural.md) | [`stories.md`](stories.md), [`readme_check.md`](readme_check.md) | to do |
| Exercise 3 | A complete mock interview | [1](../01_ai_engineer_interviews.md) | [`mock_1.md`](mock_1.md), [`mock_2.md`](mock_2.md), [`mock_3.md`](mock_3.md) | to do |
| Exercise 4 | From a wish to a specification | [5](../05_product_thinking.md) | [`spec.md`](spec.md), [`calculate.py`](calculate.py), [`no.md`](no.md) | to do |
| Bonus | Interview yourself out of your own repository | [2](../02_ai_question_bank.md), [1](../01_ai_engineer_interviews.md) | [`interviewer.py`](interviewer.py), [`evaluate.py`](evaluate.py), [`report.md`](report.md) | to do |

---

## Exercise 1: The question that you're afraid of

**File:** [`answers.md`](answers.md), [`cards.py`](cards.py), [`test_ex1.py`](test_ex1.py) · **Sub-topics:** [2](../02_ai_question_bank.md), [3](../03_backend_question_bank.md)

Make your own collection out of the two question banks.

**The full task**

```text
1. Go through all 78 questions aloud, one evening for each group. Score each one from 1 (nothing) to 4 (fluent, with an example).
2. For the 20 weakest: write your own answer into answers.md, with a trade-off and an example from your own projects. At most 120 words.
3. cards.py: a small trainer in the terminal. It shows a question, measures the time, asks for your score, and plans the next time (1, 3, 14, 45 days).
4. State in a JSON file. Order: due and weak first. An overview by subject.
5. Tests for planning: a wrong answer brings the card back to tomorrow.
6. After two weeks: how many of the 20 are now at 3 or 4?
```

**Hints**

- Record three answers on your phone and listen to them. It's unpleasant and helps more than anything else.

**Expected result**

- An overview by subject that shows you in one second what to practise next.

---

## Exercise 2: Your stories

**File:** [`stories.md`](stories.md), [`readme_check.md`](readme_check.md) · **Sub-topics:** [4](../04_project_and_behavioural.md)

**Don't** put real names, companies or internal numbers into a public repository. Use a private file for these, and only the anonymous version here.

**The full task**

```text
1. Six stories in STAR form as key words, together covering all eight themes from the table.
2. For each one: which number shows the result? If you have none, what could you honestly estimate, and how?
3. Your best project in 2 minutes, recorded. Then the 15 minutes of questions: answer all 8 questions from the table in writing.
4. Let somebody ask you "why?" ten times. Note where you had no reason. Find the reason.
5. readme_check.md: check the README of one project against the 6 points from the note, and improve it.
```

**Hints**

- Stories from university, private life or an earlier job count just as much.

**Expected result**

- You can tell each story in two minutes without reading.

---

## Exercise 3: A complete mock interview

**File:** [`mock_1.md`](mock_1.md), [`mock_2.md`](mock_2.md), [`mock_3.md`](mock_3.md) · **Sub-topics:** [1](../01_ai_engineer_interviews.md)

Three rounds with a real person, or with an AI as the interviewer, one per week.

**The full task**

```text
Round 1, coding (45 min): two medium tasks from the DSA subject, aloud, without an editor's suggestions.
Round 2, practical (90 min): a RAG system over 30 documents, with an evaluation of 10 questions and a README. Set the clock.
Round 3, system design (45 min): a task that you don't know, for example "design an AI function for a travel portal".
After each round, on one page: what was asked, where did I hesitate, what would be the better answer today, one thing to practise.
Score by the interviewer from 1 to 4 for: understanding the task, solution, communication, depth.
```

**Hints**

- If an AI is interviewing: tell it to ask one question at a time, to follow up critically, and only to give feedback at the end.

**Expected result**

- Communication improves between the first and third round, visibly in the score.

---

## Exercise 4: From a wish to a specification

**File:** [`spec.md`](spec.md), [`calculate.py`](calculate.py), [`no.md`](no.md) · **Sub-topics:** [5](../05_product_thinking.md)

Take a real request, from your work or from this list: "AI for our customer reviews", "a bot for new employees", "automatic minutes".

**The full task**

```text
1. Ten questions that you'd ask before you suggest anything.
2. Talk to two people who have the problem, for 20 minutes each. What do they do today? Write down what surprised you.
3. spec.md on one page: problem with a number, for whom, first version, not included, good means, success, stop if.
4. calculate.py: benefit and costs with three scenarios. From which error rate does the function do harm?
5. Mock it up without AI: show five people results made by hand. Would they use it?
6. no.md: reject one part of the wish in 5 sentences, with a number and an alternative.
```

**Hints**

- If nobody can say what the problem costs today, that's the first result.

**Expected result**

- A page that a manager can use to decide without asking back.

---

## Bonus: Interview yourself out of your own repository

**File:** [`interviewer.py`](interviewer.py), [`evaluate.py`](evaluate.py), [`report.md`](report.md) · **Sub-topics:** [2](../02_ai_question_bank.md), [1](../01_ai_engineer_interviews.md)

Build an assistant that conducts interviews about this repository.

```text
1. RAG over the notes: it chooses a sub-topic, asks a question, and waits for your answer.
2. It asks one follow-up question that refers to your answer.
3. It judges with four yes-or-no questions: right, trade-off named, example given, under 90 seconds? With a source from the notes.
4. Before you trust it: label 30 answers yourself, good and bad ones. How often does the judge agree with you?
5. It remembers weak subjects, and asks about these more often.
```

**Expected result**

- A judge that agrees with you in at least 85% of the cases, and a report on what it gets wrong.
