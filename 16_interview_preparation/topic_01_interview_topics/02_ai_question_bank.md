# 2: Question bank: LLMs, RAG, agents and evals

**[Topic 1: Preparing for interviews](../README.md#topic-1-preparing-for-interviews)** · **Sub-topic 2 of 5** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [1: How AI Engineer interviews work](01_ai_engineer_interviews.md) · **Next:** [3: Question bank: backend, data and cloud](03_backend_question_bank.md)

---

## Overview

40 questions about LLMs, RAG, agents, evals and operation, each with a complete answer directly below it. The answers are as long as you'd really give them in an interview: 60 to 90 seconds. The link leads to the note where you can find the details.

**After this sub-topic you can**

- answer the most frequent AI questions aloud and in your own words
- recognise which subject you should go over again
- react to follow-up questions, because you've understood the reason

**Why an AI Engineer needs it:** the questions repeat themselves. Not word for word, but by subject. Whoever has explained the 40 subjects here aloud once is hardly surprised any more.

## 1. How to practise with this

```mermaid
flowchart LR
    A["Read the question"] --> B["Answer aloud,<br/>clock at 90 s"] --> C["Compare"] --> D{"Good?"}
    D -->|"yes"| E["Again in 2 weeks"]
    D -->|"no"| F["Read the note,<br/>again tomorrow"]
```

**How to read this diagram**

This is a cycle for practising, from left to right.

1. **Read the question** and cover up the answer.
2. **Answer aloud,** with a clock at 90 seconds. In your head, every answer sounds good. Only when you say it aloud do you notice where you get stuck.
3. **Compare** it with the text.
4. **Was it good?** Then again in two weeks. That's long enough for you to have to remember, and short enough for you not to have forgotten everything.
5. **It wasn't?** Read the note that belongs to it, and try again tomorrow.

So you spend your time on what you can't do yet. **Don't learn it by heart**: replace the examples with your own. A small helper that asks what's due:

```python
from datetime import date, timedelta

STEPS = [1, 3, 14, 45]                                # days until the next time
def review(card, knew, today):
    card["level"] = min(card["level"] + 1, len(STEPS) - 1) if knew else 0
    card["due"] = today + timedelta(days=STEPS[card["level"]])
    return card

card, day = {"question": "What is RAG?", "level": -1, "due": date(2026, 12, 28)}, date(2026, 12, 28)
for knew in (True, True, False, True, True):
    day = card["due"]; review(card, knew, day)
    print(day, "knew it" if knew else "didn't  ", "-> next time", card["due"])
```

```text
2026-12-28 knew it -> next time 2026-12-29
2026-12-29 knew it -> next time 2027-01-01
2027-01-01 didn't   -> next time 2027-01-02
2027-01-02 knew it -> next time 2027-01-05
2027-01-05 knew it -> next time 2027-01-19
```

## 2. How LLMs work

**1. How does an LLM generate text?**

**Answer:** It breaks the text down into tokens and calculates, for each possible next token, a probability. One is chosen, appended, and it starts again. What looks like planning arises from this repeated step and from what it learned in training. This also explains the typical characteristics: output costs more time than input, the same question can give different answers, and it can say something false fluently, because "probable" isn't the same as "true". More: [How LLMs work](../../06_llm_engineering/topic_01_llm_foundations/01_how_llms_work.md)

**2. What is attention?**

**Answer:** The mechanism with which each token collects information from the others. It asks with a query, the others offer a key, and the similarity determines how much of their value flows in. This way, "it" finds out what it refers to. Several heads look for different relationships at the same time. The effort grows with the square of the length, that's why long contexts are expensive. More: [Attention and transformers](../../13_ml_and_deep_learning/topic_03_transformers/09_attention_and_transformers.md)

**3. What do temperature and top-p do?**

**Answer:** Temperature stretches or compresses the differences between the probabilities: 0 always takes the most probable token, high values bring variety. Top-p only leaves the smallest group whose probabilities together reach p. For extraction, I take a low value, for ideas a higher one. Many newer reasoning models no longer allow setting them, there one controls the effort. And temperature 0 doesn't guarantee exactly the same output. More: [Tokenizers and generation](../../13_ml_and_deep_learning/topic_03_transformers/10_tokenizers_and_generation.md)

**4. Why do LLMs hallucinate, and what do you do about it?**

**Answer:** They're trained to continue plausibly, and training often rewards guessing over "I don't know". It can't be switched off, only reduced and caught: give the facts in the context, demand sources and check them with code, allow a refusal explicitly and test it, use tools for numbers, and limit the task. Then measure how often it still happens. With expensive consequences, a person decides. More: [Prompts, sources and refusals](../../07_rag/topic_02_better_retrieval/07_rag_answers.md)

**5. What's a context window, and why don't you simply put everything in?**

**Answer:** The maximum number of tokens for input and output together, today up to a million. Putting in everything costs money and time with each call, and quality falls: relevant things get lost among irrelevant ones, especially in the middle. So I choose what's needed, sort it, and keep the fixed part at the front because of the cache. With small, stable collections, "everything in" can nevertheless be the simplest right solution. More: [Context engineering](../../06_llm_engineering/topic_02_prompts_and_context/05_context_engineering.md)

**6. What are reasoning models, and when do you use them?**

**Answer:** Models that write internal thinking steps before the answer. They're better at multi-step tasks: code, mathematics, planning, complicated extraction. In return, they're slower and more expensive, because thinking tokens are paid for as output. For simple classification, I take a small model or low effort. I decide it with evals and not by feeling. More: [Calling LLM APIs](../../06_llm_engineering/topic_01_llm_foundations/02_calling_llm_apis.md)

**7. What's the difference between a base model and an instruct model?**

**Answer:** The base model has only learned to continue text. The instruct model has additionally been trained with examples of conversations and preferences, so that it follows instructions, refuses, and uses tools. Applications use instruct models. Base models are a starting point for one's own training. More: [Preference tuning and distillation](../../14_fine_tuning_and_llmops/topic_01_fine_tuning/04_alignment_and_distillation.md)

**8. How do you choose a model?**

**Answer:** With my own test cases, not with public rankings. First, conditions: data protection, location, context length, tools, image input, speed. Then I compare three or four candidates on 50 to 200 cases by quality, costs and latency. I begin with a strong model to see whether the task can be solved, and then go down as long as the quality holds. And I hide the model behind an interface of my own, so that changing it stays easy. More: [Tokens, cost and latency](../../06_llm_engineering/topic_01_llm_foundations/03_tokens_cost_latency.md)

## 3. Prompts and structured output

**9. What makes a good prompt?**

**Answer:** Clear task, the necessary context, the desired format, what to do in special cases, and a few examples that also show borderline cases. Data separated from instructions, for example with tags. I explain the reason for rules, because then the model applies them properly in new situations too. Then it's treated like code: versioned, tested against evals, changed in small steps. More: [Prompting](../../06_llm_engineering/topic_02_prompts_and_context/04_prompting.md)

**10. How do you get reliable JSON out of a model?**

**Answer:** With structured output: I define a schema, for example with Pydantic, and the provider only lets through tokens that fit it. That guarantees the form, not the content. So then I check the values: does the category exist, do the sums add up, is the quote in the text? If there's an error, one retry with the error message. In addition, I handle the cases of refusal and of an answer that has been cut off. More: [Structured output](../../06_llm_engineering/topic_02_prompts_and_context/06_structured_output.md)

**11. What's prompt caching?**

**Answer:** The provider stores the calculated state for the beginning of a prompt. If the next request begins with exactly the same tokens, this part costs only around a tenth and the first token comes sooner. So: fixed things at the front (system prompt, tools, examples), variable things at the back. One timestamp at the beginning destroys it completely. I monitor the share of cached tokens. More: [Caching and model routing](../../06_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md)

**12. How does tool calling work?**

**Answer:** I describe functions with a name, a purpose and a schema. The model doesn't run anything itself, but answers with "call get_order with id 42". My code checks the arguments and rights, carries it out, and gives back the result. Then the model continues. The responsibility for security lies in my code. Good descriptions and helpful error messages influence quality more than the prompt. More: [Tool calling](../../06_llm_engineering/topic_02_prompts_and_context/07_tool_calling.md)

## 4. RAG

**13. Explain RAG.**

**Answer:** Retrieval-augmented generation: before answering, one searches for suitable text sections in one's own documents and gives them to the model along with the question. This way, it can answer with current, internal knowledge and name sources. Two parts: reading in (extract text, divide, embeddings, index) and asking (search, rerank, build the context, answer). Most mistakes come from the search, not from the model, that's why I measure both separately. More: [What RAG is and when to use it](../../07_rag/topic_01_retrieval_basics/01_rag_overview.md)

**14. How do you choose the chunk size?**

**Answer:** By the documents and questions. I follow the structure: sections, paragraphs, tables as a whole. As a beginning 300 to 500 tokens with a little overlap, plus the title and section as context. Too small, and the connection is missing. Too large, and the embedding becomes blurred. Then I test three sizes with 50 to 100 questions and look at recall. Often it helps to search small and hand over large. More: [Loading and chunking documents](../../07_rag/topic_01_retrieval_basics/03_chunking.md)

**15. What are embeddings, and how do you compare them?**

**Answer:** Lists of numbers that represent the meaning of a text, so that similar texts lie near each other. They're compared with cosine similarity, with normalised vectors simply the dot product. Important: the same model for documents and questions, and when changing the model, everything has to be calculated anew. They're weak with exact terms, numbers and negation. More: [Embeddings](../../07_rag/topic_01_retrieval_basics/02_embeddings.md)

**16. Why hybrid search and reranking?**

**Answer:** Vector search finds the same meaning, word search exact terms such as error codes. Together, they find more. The lists are combined by rank. Then a reranker looks at the question and each candidate **together** and orders the best 50 anew. That's more exact than comparing two separately calculated vectors, but too slow for millions. Usually these two steps bring more than any other embedding model. More: [Hybrid search and reranking](../../07_rag/topic_02_better_retrieval/05_hybrid_search_reranking.md)

**17. How does a vector database find something so quickly among millions?**

**Answer:** With an approximate index, mostly HNSW: a graph with several levels, in which one jumps from neighbour to neighbour in the direction of the question. It only looks at a few thousand vectors instead of all of them, and in return occasionally misses a real neighbour. With `ef_search`, one sets the balance between accuracy and speed. Filters are the difficult part: with strict filters, too few results can remain. More: [Vector databases](../../07_rag/topic_01_retrieval_basics/04_vector_databases.md)

**18. Your RAG system gives a wrong answer. How do you proceed?**

**Answer:** From back to front in the trace. Is the right section in the context? If yes, the model or prompt is to blame: unclear instruction, contradictory sources, too much irrelevant text. If no: was it among the 50 candidates and lost in reranking? If not there either: is it in the index at all? Perhaps the extraction swallowed the table, or the chunk is badly cut. So I know the step, then I correct it and add the case to the evals. More: [Evaluating RAG](../../08_evals_and_observability/topic_02_evaluating_systems/05_rag_evaluation.md)

**19. How do you handle access rights in RAG?**

**Answer:** The filter belongs into the search, before the model sees anything. Each chunk carries tenant and groups, the user's groups come from the verified token. A sentence in the prompt isn't protection. Changes of rights have to reach the index quickly, caches contain the rights in the key, and an automatic test checks that nobody finds other people's documents. More: [Permissions, updates and deletion](../../07_rag/topic_03_production_rag/10_permission_aware_rag.md)

**20. RAG or a long context?**

**Answer:** If everything fits into the context comfortably, is stable and is asked about often, putting it all in with caching is simple and good. RAG is worthwhile with large or changing amounts, with rights per person, and if costs and sources matter. Mixed forms are frequent: find the right documents with search, and then hand over whole documents instead of small pieces. More: [Advanced RAG](../../07_rag/topic_03_production_rag/11_advanced_rag.md)

**21. RAG or fine-tuning?**

**Answer:** RAG for knowledge, especially if it changes or needs sources. Fine-tuning for behaviour: format, style, a narrow task, or to replace a large model with a small one. First evals and a better prompt, then RAG, then possibly training. They can be combined. More: [Fine-tuning, RAG or a better prompt](../../14_fine_tuning_and_llmops/topic_01_fine_tuning/01_when_to_fine_tune.md)

## 5. Agents

**22. What's an agent?**

**Answer:** A model that uses tools in a loop, and decides itself what the next step is, until the aim is reached. In contrast, with a workflow, the steps are fixed in the code. Agents fit tasks whose way isn't known beforehand. If I can draw the steps, I build a workflow, because it's cheaper, quicker and easier to test. More: [Agents and workflows](../../09_agents_and_mcp/topic_01_agent_foundations/01_what_agents_are.md)

**23. How do you prevent an agent from running endlessly or causing damage?**

**Answer:** Limits in the code: maximum steps, time, costs, and recognition of repeated identical calls. Tools with the smallest rights. Reading freely, writing with checks, and what can't be undone only after confirmation by a person. Actions idempotent. Everything traced. The model may suggest anything, but the program decides what's allowed. More: [Agents in production](../../09_agents_and_mcp/topic_03_mcp_and_production/10_agents_in_production.md)

**24. How do you design good tools?**

**Answer:** From the task's point of view, not from the interface: one `find_customer_orders` instead of four technical calls. Clear names, descriptions with "use this if ...", few parameters with fixed values, short results with what's necessary for the next step. Error messages that say what to do. And few tools, because with 50 the choice becomes worse. I read traces and improve descriptions where it chooses wrongly. More: [Designing good tools](../../09_agents_and_mcp/topic_01_agent_foundations/03_tools_design.md)

**25. When do you use several agents?**

**Answer:** Rarely. It's worthwhile if subtasks are independent and can run in parallel, if each needs a lot of context that would disturb the others, or for a separate check. The costs are several times higher, and information gets lost at handovers. I begin with one agent and good tools, and only divide when I can show with evals that it helps. More: [Several agents](../../09_agents_and_mcp/topic_02_langgraph_and_multi_agent/07_multi_agent.md)

**26. What's MCP?**

**Answer:** The Model Context Protocol: an open standard for how applications connect tools and data to models. A server offers tools, resources and prompts, and any compatible client can use them. So one writes the connection to Jira once and not for each assistant. Security remains important: foreign servers can do harm through descriptions and results, and rights should belong to the user and not to the server. More: [Model Context Protocol](../../09_agents_and_mcp/topic_03_mcp_and_production/08_mcp.md)

**27. How do you test an agent?**

**Answer:** At three levels. The result: is the task solved, checked at the end state, for example in a test database? The way: right tools, no forbidden ones, few steps. And individual tools with ordinary tests. Because runs differ, I run each case several times and look at the success rate. Every failure from operation becomes a case. More: [Evaluating agents](../../08_evals_and_observability/topic_02_evaluating_systems/06_agent_evaluation.md)

## 6. Evals

**28. How do you evaluate an LLM application?**

**Answer:** First I look at 50 to 100 real outputs and name the kinds of mistakes. From these come test cases and metrics. What code can check, code checks: format, sources, numbers. For the rest, a judge with a clear yes-or-no question, which I calibrate against human ratings. It runs in CI with every change, and in operation on a sample. The dataset grows with every mistake. More: [Why evals, and error analysis](../../08_evals_and_observability/topic_01_measuring_quality/01_why_evals.md)

**29. What's an LLM judge, and how do you trust it?**

**Answer:** A model that evaluates answers by criteria. I trust it only after a comparison: 100 cases labelled by hand, and from this, how often it finds real mistakes and how often it raises a false alarm. It has known weaknesses: prefers long answers, the first of two, and its own style. So single questions with yes or no, reasons first, swap the order, and check again after a model change. More: [LLM as a judge](../../08_evals_and_observability/topic_01_measuring_quality/04_llm_as_judge.md)

**30. The new version has 84 instead of 81% in the evals with 100 cases. Do you release it?**

**Answer:** Not because of that number. With 100 cases, the uncertainty is around 7 to 8 points, so it can be chance. I compare the same cases in pairs: how many became better, how many worse? I read the ones that became worse. If something important is among them, no. Otherwise more cases, or a canary with a comparison in operation. More: [Metrics and the statistics you need](../../08_evals_and_observability/topic_01_measuring_quality/03_metrics_and_statistics.md)

**31. Which metrics do you use for retrieval?**

**Answer:** Recall@k: is the necessary section among the first k? That's the most important, because what's missing can't be answered. MRR or nDCG if the order matters. Precision, if too much irrelevant stuff disturbs. For this, I need questions with the right sections, 50 to 100 as a beginning. More: [Evaluating RAG](../../08_evals_and_observability/topic_02_evaluating_systems/05_rag_evaluation.md)

## 7. Operation, costs, security

**32. How do you reduce costs and latency?**

**Answer:** First measure where they arise. Then: smaller model for simple cases, prompt caching, shorter context, shorter output, parallel steps, batch for everything that isn't urgent. For perceived speed, streaming. For each measure, the evals run, so that I notice what the saving costs. Often one step can simply be left out. More: [Tokens, cost and latency](../../06_llm_engineering/topic_01_llm_foundations/03_tokens_cost_latency.md)

**33. What do you do if the provider fails?**

**Answer:** Timeouts, one or two retries with random waiting times, then a circuit breaker and a second provider or a smaller model, tested beforehand with the same evals. If everything fails, a useful remainder: search results without a formulated answer. Background jobs wait in the queue. More: [Reliability](../../15_system_design/topic_01_building_blocks/06_reliability.md)

**34. What's prompt injection, and how do you protect yourself?**

**Answer:** Text from outside, for example a document or an e-mail, contains instructions that the model follows. It can't be ruled out completely, because instructions and data go through the same channel. So I limit the damage: private data, foreign content and a way to the outside never together without a barrier, minimal rights for tools, confirmation for actions, outputs treated as untrusted. Filters are an addition and not the solution. More: [Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md)

**35. What do you log?**

**Answer:** Per request a trace with each step: input, sections found with scores, prompt version, model, output, tokens, costs, times, tool calls, feedback. With a release ID, so that changes can be recognised. Personal data masked, access limited, deletion after a period. From this come dashboards, alarms and new eval cases. More: [Tracing and monitoring](../../08_evals_and_observability/topic_03_evals_in_production/08_tracing_and_monitoring.md)

**36. How do you protect personal data with an external model?**

**Answer:** First: is it necessary at all? Only send what the task needs, replace names with placeholders where possible. A contract for data processing, no training with our data, a suitable region, short storage. For particularly sensitive things, a model in our own cloud or our own building. And the same rules for logs and evals, they're often forgotten. More: [Personal data, budgets and audit logs](../../10_auth_and_ai_security/topic_03_api_and_ai_security/12_privacy_and_audit.md)

**37. How do you roll out a new prompt?**

**Answer:** Like code: version, review by somebody else, evals against the current one, then 5% of the traffic, compare feedback, refusals and costs, then more. The old version stays one click away. More: [Deployment and releases](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/05_deployment_strategies.md)

## 8. Models and training

**38. Explain LoRA.**

**Answer:** Instead of changing all the weights, one freezes them and trains two narrow matrices beside each layer, whose product is added. That's under one percent of the parameters, fits on a small GPU, and the result is a file of a few dozen megabytes. Several can run on one base model. More: [LoRA and QLoRA](../../14_fine_tuning_and_llmops/topic_01_fine_tuning/03_lora_and_qlora.md)

**39. What's quantization?**

**Answer:** Storing weights with fewer bits, for example 8 or 4 instead of 16. The model needs half or a quarter of the memory, and is usually quicker. With 8 bits, one hardly notices a difference, with 4 bits a little, especially with calculations and rare languages. I measure it on my own task. More: [Quantization](../../14_fine_tuning_and_llmops/topic_02_llmops/05_quantization.md)

**40. When would you run an open model yourself?**

**Answer:** If data may not leave the building, the load is high and even, or we need our own adaptations. With little traffic, the API is cheaper, because a GPU costs money at night too. I calculate with a realistic utilisation and include the operation. More: [Serving models with vLLM](../../14_fine_tuning_and_llmops/topic_02_llmops/06_serving_with_vllm.md)

## How an AI Engineer uses this

Two weeks before an interview: 40 questions on cards, each one aloud. First round: 17 good, 14 halting, 9 bad. Of the 9, five are about agents and four about evals. So it's clear what the next few days are for.

For each of the 9: read the note, write a small program, answer aloud again the next day. In the second round, 31 are good.

What makes the difference is the examples. "Recall@5 rose from 71 to 89%, because part numbers are found with word search" sticks. A definition doesn't. So write down **your own** number or story for each of the 40, even if it's only from an exercise in this repository.

## Common mistakes

- Reading the answers instead of speaking them.
- Learning the wording by heart.
- Only practising favourite subjects.
- Mentioning terms that you can't explain with one follow-up question.
- Forgetting trade-offs: "it's better" is never a complete answer.

## Interview questions with answers

**Question 1: Which development in AI do you find overrated, and which underrated?**

**Answer:** They want an opinion with reasons. For example: overrated are systems with many agents that talk to each other, because in most cases one agent with good tools is cheaper and more reliable, and I've seen that in my own evals. Underrated is evaluation: a hundred good test cases bring more progress than any change of model. Then I say what would change my mind.

**Why it matters:** They're testing whether you think for yourself or repeat headlines.

**Real example:** Name something that you've tried out yourself, with a result.

**Follow-up:** How do you keep up to date? **Answer:** Few good sources, regularly, and I try out what could change my work with my own evals, instead of reading everything.

---

**Question 2: Explain to a ten-year-old what a language model is.**

**Answer:** "Imagine somebody who has read nearly all the books in the world. If you begin a sentence, they can guess very well how it goes on. That's how it writes: always guessing the next word. It knows a lot because it has read so much. But it sometimes also guesses wrongly, and doesn't notice. So we check important things."

**Why it matters:** Whoever has understood something can say it simply. In everyday work, you explain it to managers and customers.

**Real example:** Exactly this explanation helps in the first workshop with every specialist department.

**Follow-up:** And how does it know what's in our documents? **Answer:** "We put the right page in front of it before it answers. It then reads it aloud in its own words."

### More questions, short answers

1. **What does "grounded" mean?** The answer is supported by the given sources.
2. **What's a system prompt?** The standing instruction of the developer, with priority over the user's message.
3. **What's few-shot?** Giving a few examples in the prompt.
4. **What's a token?** A piece of text, around 4 characters in English, more tokens in Hindi.

## Quick revision

- 60 to 90 seconds: answer, how, trade-off, own example.
- Aloud, with a clock, repeated at intervals.
- Mark the bad ones and work on exactly these.

## Quick self-check

1. Choose three numbers between 1 and 40 at random and answer them aloud, without looking.
2. For which of the 40 do you have an example from your own work?
3. Which one would you least like to be asked?

<details>
<summary>Answers</summary>

1. Compare them with the text: did your answer contain a trade-off?
2. For those without one: which exercise in this repository could give you one?
3. That's the one to practise today.

</details>

## Resources

- [Chip Huyen: AI Engineering, resources](https://github.com/chiphuyen/aie-book): summaries and studies for each subject
- [Anthropic: building effective agents](https://www.anthropic.com/engineering/building-effective-agents): the text on which many agent questions are based
- [Hamel Husain: evals FAQ](https://hamel.dev/blog/posts/evals-faq/): answers from practice

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Preparing for interviews.

**Previous:** [1: How AI Engineer interviews work](01_ai_engineer_interviews.md) · **Next:** [3: Question bank: backend, data and cloud](03_backend_question_bank.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2016_interview_preparation/topic_01_interview_topics/02_ai_question_bank.md)*
