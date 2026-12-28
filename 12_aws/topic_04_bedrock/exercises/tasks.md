# Exercises for Topic 4: Amazon Bedrock

[All topics](../../README.md)

**Sub-topics:** [15: Amazon Bedrock Architecture and Foundation Models](../15_bedrock_architecture.md) · [16: Bedrock Model Access and APIs: Converse API and InvokeModel API](../16_bedrock_apis.md) · [17: Amazon Titan Embeddings](../17_bedrock_embeddings.md) · [18: Bedrock Knowledge Bases](../18_bedrock_knowledge_bases.md) · [19: Bedrock Agents](../19_bedrock_agents.md) · [20: Bedrock Guardrails](../20_bedrock_guardrails.md) · [21: Model Evaluation and Fine-tuning](../21_model_evaluation_finetuning.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | One client for several models | [15](../15_bedrock_architecture.md), [16](../16_bedrock_apis.md) | [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | Embeddings compared | [17](../17_bedrock_embeddings.md) | [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | Knowledge Base against your own RAG | [18](../18_bedrock_knowledge_bases.md), [20](../20_bedrock_guardrails.md) | [`ex3.py`](ex3.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | An agent on AWS | [19](../19_bedrock_agents.md), [16](../16_bedrock_apis.md) | [`agent.py`](agent.py), [`tools.py`](tools.py), [`ex4.md`](ex4.md) | to do |
| Bonus | Customising a model, or not | [21](../21_model_evaluation_finetuning.md) | [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: One client for several models

**File:** [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py), [`ex1.md`](ex1.md) · **Sub-topics:** [15](../15_bedrock_architecture.md), [16](../16_bedrock_apis.md)

Write a small client for the Converse API that you'd use in a real project.

**The full task**

```text
1. ask(messages, model, tools=None, schema=None, stream=False) with the Converse API.
2. A result with text, tool calls, stop reason, tokens, duration and costs in cents.
3. Errors: throttled (repeat with pauses), access denied (clear message), input too long (shorten or refuse),
   timeout. Each one as its own exception.
4. The same 20 questions to 3 models: quality (you judge), duration, costs. Table in ex1.md.
5. Structured output for one of the tasks, checked with Pydantic.
6. Tests with a stand-in for the client, including the stream.
```

**Hints**

- In boto3, set the read timeout higher than 60 seconds, and limit its own repetitions.
- Many newer models need an inference profile instead of the plain model ID.

**Expected result**

- Changing the model is one word, and the table contradicts at least one of your assumptions.

---

## Exercise 2: Embeddings compared

**File:** [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) · **Sub-topics:** [17](../17_bedrock_embeddings.md)

Find the right embedding model and the right number of dimensions for your data.

**The full task**

```text
1. 200 sections in two languages and 40 questions with the right section.
2. Titan with 256, 512 and 1024 dimensions, and one more model from Bedrock.
3. Measure Hit@1, Hit@5, MRR, and separately: question in Hindi, document in English.
4. Costs for 1 million sections, and memory for the vectors.
5. Compute all of them with a cache on disk, so that a second run costs nothing.
```

**Hints**

- Normalise the vectors, then the dot product is enough.
- With parallel calls, watch the limit for requests per minute.

**Expected result**

- A recommendation with numbers: how much quality do you lose with 256 dimensions, and what do you save?

---

## Exercise 3: Knowledge Base against your own RAG

**File:** [`ex3.py`](ex3.py), [`ex3.md`](ex3.md) · **Sub-topics:** [18](../18_bedrock_knowledge_bases.md), [20](../20_bedrock_guardrails.md)

Build the same assistant once with the managed service and once yourself.

**The full task**

```text
1. 30 documents, among them 5 with tables and 3 scanned ones. 40 questions, 10 of them without an answer.
2. Knowledge Base with S3 Vectors or another cheap store. Metadata with department, filter per user.
3. Your own RAG from the RAG subject, with the same documents.
4. Measure both: hits, faithfulness, correct refusals, duration, costs per question, costs per month at rest.
5. A guardrail with denied topics, personal data and a grounding check. What does it stop wrongly?
6. In ex3.md: which one for a team of two, which one for a product? Delete everything afterwards.
```

**Hints**

- The costs at rest depend above all on the vector store. Look at them before you create it.
- Changes in S3 are only found after a synchronisation.

**Expected result**

- A table with at least 8 rows, and a decision that isn't simply "it depends".

---

## Exercise 4: An agent on AWS

**File:** [`agent.py`](agent.py), [`tools.py`](tools.py), [`ex4.md`](ex4.md) · **Sub-topics:** [19](../19_bedrock_agents.md), [16](../16_bedrock_apis.md)

Build an agent and run it on AgentCore.

**The full task**

```text
1. An agent for bookings: find a room, check the calendar, book, cancel. Data in DynamoDB. With Strands or LangGraph.
2. First run it locally with 15 tasks and a check of the end state.
3. Then in the AgentCore Runtime. Which code did you have to change?
4. The identity of the user reaches the tools. A user can't cancel the bookings of another.
5. Limits: steps, costs, duration. A trace per run in CloudWatch.
6. In ex4.md: what does Agents Classic do differently, and why do you no longer begin new projects with it?
```

**Hints**

- Work with a stand-in for the model until the tools are right.
- Look at the prices of runtime, memory and gateway separately.

**Expected result**

- 13 of 15 tasks, the same rate locally and on AWS.

---

## Bonus: Customising a model, or not

**File:** [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [21](../21_model_evaluation_finetuning.md)

Decide with an evaluation whether a customised model is worth it.

**The full task**

```text
1. A task with a fixed format: 300 examples, for example assigning support tickets to 12 categories.
2. Compare: small model with a short prompt, small model with 10 examples, large model with a short prompt.
3. Calculate for a customised small model: training, storage, operation per month. From how many calls is it worthwhile?
4. Only if your calculation says yes: customise it, and measure on examples that weren't in the training.
5. An evaluation job with a judge in Bedrock. How often does it agree with you?
6. In bonus.md: the decision as a page for management.
```

**Hints**

- Point 3 is the heart of it. For most, the exercise ends there, and that's a good result.

**Expected result**

- A number of calls per month from which it pays off, with the calculation for it.
