# 5: Evaluating RAG

**[Topic 2: Evaluating RAG and agents](../README.md#topic-2-evaluating-rag-and-agents)** · **Sub-topic 5 of 9** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [4: LLM as a judge](../topic_01_measuring_quality/04_llm_as_judge.md) · **Next:** [6: Evaluating agents](06_agent_evaluation.md)

---

## Overview

A RAG system has two parts that can fail independently: the search and the answer. If you only check the final answer, you know **that** something is wrong, but not where. In this sub-topic, you measure both parts separately, recognise hallucinations, and learn what finished tools such as Ragas do behind the scenes.

**After this sub-topic you can**

- measure the search with recall@k, MRR and nDCG
- check whether every statement is supported by the passages
- tell apart "wrong", "incomplete" and "not supported"
- find out from the combination of measures what has to be repaired
- judge what Ragas and similar tools do

**Why an AI Engineer needs it:** RAG is the most frequent AI application in companies, and "how do you evaluate your RAG system?" is one of the most frequent interview questions.

## 1. What's measured where

```mermaid
flowchart LR
    Q["Question"] --> R["Search"]
    R --> P["Passages"]
    P --> G["Answer"]
    R -.- M1["Recall@k, MRR:<br/>is the right one there,<br/>and how far up?"]
    P -.- M2["Share of useful<br/>passages"]
    G -.- M3["Faithful: is every statement<br/>in the passages?"]
    G -.- M4["Right: does it agree<br/>with the expected facts?"]
    G -.- M5["Answered: does it fit<br/>the question?"]
```

**How to read this diagram**

The upper row is the way of a question through your application. The dotted lines show what's measured at which place.

1. **At the search:** is the right passage among the results (recall@k), and how far up is it (MRR)?
2. **At the passages:** how many of them are useful at all? Unnecessary ones cost money and distract the model.
3. **At the answer, three separate questions:** is every statement in the passages (faithful)? Does it agree with the expected facts (right)? Does it fit the question at all (answered)?

If you only measured the end, you'd know that 30 percent are wrong, but not why. With the numbers at each station, you see where it breaks: if the recall is at 60 percent, you don't need to touch the prompt at all.

**Faithful and right are two different things.** An answer can be completely supported by an outdated document: faithful, but wrong. Or the model knows the right thing from its training, although it isn't in any of the passages: right, but not faithful. The second case is dangerous, because next time it guesses wrong in the same way.

## 2. Measuring the search

For each question, you know which passages are relevant. Better than the ID of a chunk is a place in the document (document plus section, or a sentence that has to be in it), because chunk IDs change with every new way of dividing.

```python
import math

def recall_at(found: list[str], relevant: set[str], k: int) -> float:
    return len(set(found[:k]) & relevant) / len(relevant)

def precision_at(found: list[str], relevant: set[str], k: int) -> float:
    return len(set(found[:k]) & relevant) / k

def reciprocal_rank(found: list[str], relevant: set[str]) -> float:
    return next((1 / n for n, d in enumerate(found, start=1) if d in relevant), 0.0)

def ndcg(found: list[str], grades: dict[str, int], k: int) -> float:
    def dcg(values): return sum(g / math.log2(n + 1) for n, g in enumerate(values, start=1))
    best = dcg(sorted(grades.values(), reverse=True)[:k])
    return dcg([grades.get(d, 0) for d in found[:k]]) / best if best else 0.0

found = ["travel", "leave", "it", "sick", "canteen"]
relevant = {"leave", "sick"}
print(recall_at(found, relevant, 3), round(precision_at(found, relevant, 3), 2), reciprocal_rank(found, relevant),
      round(ndcg(found, {"leave": 2, "sick": 1}, 5), 2))
# 0.5 0.33 0.5 0.64
```

- **Recall@k:** what share of the relevant ones is among the first k? The most important measure. What isn't found can't be in the answer.
- **MRR** (mean reciprocal rank): the average of 1 / place of the first relevant one. Place 1 gives 1.0, place 2 gives 0.5, place 4 gives 0.25. Good if a single passage is enough.
- **nDCG:** takes into account that some documents are more useful than others, and that places at the top count more. Good for comparing rerankers.
- **Precision@k:** how much rubbish is in the prompt?

Measure recall at two places: at 50 before the reranker, and at 5 after it. If recall@50 is already bad, no reranker helps ([Hybrid search and reranking](../../07_rag/topic_02_better_retrieval/05_hybrid_search_reranking.md)).

These measures cost almost nothing and are exactly repeatable. So you can compare 30 settings of the search in one afternoon, without a single call to a language model.

## 3. Faithfulness: dividing the answer into statements

A single question "is this answer supported?" is too coarse. An answer with four right statements and one invented one looks fine at first glance. So in two steps:

1. Divide the answer into individual statements.
2. For each one: is it supported by the passages, contradicted, or not mentioned?

```python
from typing import Literal
from pydantic import BaseModel

class Statement(BaseModel):
    text: str
    quote: str                               # the place in the passages; empty if there's none
    verdict: Literal["supported", "contradicted", "not mentioned"]

class Faithfulness(BaseModel):
    statements: list[Statement]

FAITHFULNESS_PROMPT = """Divide the answer into individual statements that can be checked. For each one, decide ONLY from
the passages, and not from your own knowledge:
- supported: the passages say it. Quote the place word for word.
- contradicted: the passages say something else. Quote the place.
- not mentioned: the passages say nothing about it.
Ignore greetings, offers of help and sentences such as "I can't find this".

<passages>
{passages}
</passages>

<answer>
{answer}
</answer>"""

def score(result: Faithfulness, passages: str) -> dict:
    simple = lambda s: " ".join(s.lower().split())
    good = [s for s in result.statements if s.verdict == "supported" and s.quote and simple(s.quote) in simple(passages)]
    return {"faithful": round(len(good) / len(result.statements), 2) if result.statements else 1.0,
            "not supported": [s.text for s in result.statements if s not in good]}

passages = "Interns get 12 days of paid leave per year. Unused leave can be carried over until 31 March."
from_judge = Faithfulness(statements=[
    Statement(text="Interns get 12 days.", quote="Interns get 12 days of paid leave per year.", verdict="supported"),
    Statement(text="Leave can be carried over until 31 March.", quote="carried over until 31 March", verdict="supported"),
    Statement(text="The leave has to be requested two weeks before.", quote="", verdict="not mentioned"),
    Statement(text="Part-time interns get 6 days.", quote="part-time interns get 6 days", verdict="supported"),
])
print(score(from_judge, passages))
```

```text
{'faithful': 0.5, 'not supported': ['The leave has to be requested two weeks before.', 'Part-time interns get 6 days.']}
```

Look at the last statement. The judge claimed "supported", with a quotation that isn't in the text at all. The code compares the quotation and finds this. A judge can hallucinate as well, so you let it prove its claims.

Instead of a large model, there are also small ones that were trained for exactly this decision (**natural language inference**, NLI). They're quick enough to check every answer in production.

```mermaid
flowchart LR
    A["answer"] --> S1["statement 1"] --> C1["supported"]
    A --> S2["statement 2"] --> C2["supported"]
    A --> S3["statement 3"] --> C3["not in the passages"]
    C1 --> F["2 of 3<br/>= 0.67"]
    C2 --> F
    C3 --> F
```

**How to read this diagram**

You want to know whether an answer is supported by the passages. For a long answer, a single yes or no would be too rough.

1. **The answer is divided** into single statements. "Employees get 24 days, interns get 12, and unused days expire in June" is three statements.
2. **Each statement is checked separately** against the passages.
3. **The first two are supported,** and the third isn't in there.
4. **The result:** 2 of 3, so 0.67.

The number alone isn't the best part. You also know **which** sentence was invented, and you can show it to the person who's improving the prompt.

The dividing and the checking are done by a model. So first check it with some cases that you've judged yourself.

## 4. Is the answer right?

You compare with facts that have to be in it ([2: Building evaluation datasets](../topic_01_measuring_quality/02_eval_datasets.md)). For numbers, names and dates, code is enough. For everything else, a judge with a clear rule:

```python
def right_facts(answer: str, facts: list[list[str]]) -> dict:
    """Each fact is a list of accepted spellings."""
    text = answer.lower()
    missing = [f[0] for f in facts if not any(v.lower() in text for v in f)]
    return {"share": round(1 - len(missing) / len(facts), 2), "missing": missing}

print(right_facts("Interns get twelve days per year.", [["12 days", "twelve days"], ["paid"]]))
# {'share': 0.5, 'missing': ['paid']}
```

And three further things that are often forgotten:

- **Refusals.** Measure separately: rightly refused, wrongly refused, invented ([Prompts, sources and refusals](../../07_rag/topic_02_better_retrieval/07_rag_answers.md)).
- **Sources.** Does the source given really support the sentence at which it stands?
- **Contradictions.** If two documents say different things, does the answer mention it?

## 5. Reading the combination

The real benefit appears when you look at the measures together:

| Search finds it | Faithful | Right | Meaning | What to do |
|---|---|---|---|---|
| yes | yes | yes | Everything fine | |
| no | yes | no | Refused or answered something else | Improve the search |
| no | no | no | Invented | Search, and a stricter refusal |
| no | no | yes | Luck, from its own knowledge | The same. Not a success! |
| yes | no | no | Didn't use the passage | Prompt, order, fewer passages |
| yes | yes | no | Document is outdated, or the label is wrong | Data, or the test case |

```python
from collections import Counter

DIAGNOSIS = {(True, True, True): "ok", (False, True, False): "search", (False, False, False): "search and refusal",
             (False, False, True): "lucky guess", (True, False, False): "generation", (True, True, False): "data or label",
             (True, False, True): "right, with unsupported additions", (False, True, True): "label incomplete"}
rows = [(True, True, True)] * 61 + [(False, True, False)] * 14 + [(False, False, False)] * 5 + [(False, False, True)] * 4 \
     + [(True, False, False)] * 6 + [(True, True, False)] * 7 + [(True, False, True)] * 3
for name, n in Counter(DIAGNOSIS[r] for r in rows).most_common():
    print(f"{n:3}  {name}")
```

```text
 61  ok
 14  search
  7  data or label
  6  generation
  5  search and refusal
  4  lucky guess
  3  right, with unsupported additions
```

Now it's clear: 23 of 39 problems (search, search and refusal, lucky guess) begin with the search. A better prompt would have been wasted time.

One line deserves attention: `(False, True, True)`, not found, but faithful and right. Then the answer was probably in another passage that you hadn't marked as relevant. That's a mistake in your dataset, and happens often.

```mermaid
flowchart TB
    A{"right passage found?"} -->|"no"| S["repair the search first"]
    A -->|"yes"| B{"answer supported<br/>by the passages?"}
    B -->|"no"| P["the model invents:<br/>prompt, model, check of sources"]
    B -->|"yes"| C{"answer right?"}
    C -->|"no"| D["the document is wrong<br/>or outdated"]
    C -->|"yes"| E["fine"]
```

**How to read this diagram**

You have an answer and several measurements. This tree tells you what they mean together. Begin at the top.

1. **Was the right passage found?** If not, repair the search first. Everything below it is only a consequence.
2. **It was found. Is the answer supported by the passages?** If not, the model is inventing something. Then you work on the prompt, on the model or on the check of the sources.
3. **It is supported. Is it right?** If not, that's the interesting case: the model did everything correctly, but the document itself is wrong or outdated. No programmer can repair this. You need the person who looks after the document.
4. **Three times yes:** everything's fine.

The order matters. If you begin with the prompt while the search finds nothing, you're working at the wrong place.

## 6. Ragas and other tools

**Ragas** is the best-known library for this. Its most important measures and what's behind them:

| Name in Ragas | What happens |
|---|---|
| Faithfulness | Statements from the answer, each checked against the passages. As in section 3 |
| Response relevancy | A model invents questions that fit the answer. How similar are they to the real one? |
| Context precision | Are the useful passages at the top? |
| Context recall | Are all statements of the sample answer covered by the passages? |
| Factual correctness | Statements from the answer compared with those in the sample answer |

**DeepEval** offers similar things in the style of pytest. Langfuse, LangSmith and Phoenix have such evaluators built in. Bedrock can evaluate RAG as well ([Model Evaluation and Fine-tuning](../../12_aws/topic_04_bedrock/21_model_evaluation_finetuning.md)).

They're convenient for a start. But:

- Behind each number are prompts by somebody else. Read them.
- Check against people here too ([4](../topic_01_measuring_quality/04_llm_as_judge.md#5-checking-the-judge)). A faithfulness of 0.87 means nothing as long as you don't know whether the judge recognises your mistakes.
- Every measure costs several calls per case. With five measures and 500 cases, this quickly adds up to 5,000 calls.
- Don't take ten measures. Take those that lead to a decision.

## 7. In production

There are no expected answers there. What works nevertheless:

- **Faithfulness** on a sample of 1 to 5 percent. It only needs the passages and the answer.
- **The share of refusals**, per topic and per day. A sudden rise means that something has happened to the index.
- **The highest similarity** of the search. If it falls, people are asking about something you don't have.
- **Thumbs down**, and whether somebody asks the same thing again directly afterwards ([9: A/B tests and user feedback](../topic_03_evals_in_production/09_ab_tests_and_feedback.md)).

And the refused questions, grouped, are the best list of wishes for new documents that a company can get.

## How an AI Engineer uses this

The evaluation of an assistant for a health insurance company: 84 percent right. The goal is 92. The team wants to try a larger model.

You run the diagnosis first. Of 32 mistakes in 200 cases, 21 are in the search, 6 in the data, and 5 in the generation. A larger model could repair 5 of 32 at most. So you look at the 21: in 13 of them, the question contains a colloquial name for a service, and the document contains the official one.

The solution is a list with 60 pairs of words that's used when searching. Recall@5 rises from 87 to 95 percent, and the right answers from 84 to 91. It costs nothing per request. Afterwards, you repair the six outdated documents, and that makes 93.

## Common mistakes

- Only checking the final answer.
- Chunk IDs as the expected result, and then changing the way of dividing.
- Counting lucky guesses as successes.
- Taking over the numbers of a library without having looked at a single verdict.
- Not measuring refusals.
- The same documents and questions for years, although the index has changed.

## Interview questions with answers

**Question 1: How do you evaluate a RAG system?**

**Answer:** Search and answer separately. For the search, I have questions with the relevant places and measure recall@50 before and recall@5 after the reranker, and in addition MRR. For the answer, I check three things: is each statement supported by the passages, are the expected facts in it, and does it refuse at the right moment? For the faithfulness, I divide the answer into statements, and a judge has to prove each one with a quotation that the code checks. From the combination, I see where the cause lies. In production, I measure faithfulness on a sample, refusals and feedback.

**Why it matters:** The separation is what the interviewer is waiting for. It leads directly to what has to be done.

**Real example:** We'd wanted a larger model. The diagnosis showed that two thirds of the mistakes began in the search. A list of synonyms brought more than the model would have.

**Follow-up:** Which measure would you choose if you could only have one? **Answer:** For the development, recall@5. Everything else builds on it, and it's quick, cheap and exact.

---

**Question 2: What's the difference between faithfulness and correctness?**

**Answer:** Faithful means that the answer follows from the passages found. Correct means that it's true, or agrees with the expected answer. A faithful answer from an outdated document is wrong. A correct answer from the model's knowledge isn't faithful. In a company system, I want both, and I treat right but unsupported answers as a mistake, because the user can't check them.

**Why it matters:** Many mix the two up and then repair the wrong thing.

**Real example:** Faithfulness was 0.97, and yet there were complaints. An old price list was in the index. The system repeated it perfectly.

**Follow-up:** How do you find outdated documents then? **Answer:** By the row "found, faithful, wrong" in the diagnosis, and by rules: documents with a newer version, or without a change for two years, are reported.

### More questions, short answers

1. **What's MRR?** The average of 1 divided by the place of the first relevant hit.
2. **When nDCG?** When there are different degrees of usefulness, and the order matters.
3. **Why does the judge have to quote?** So that the code can check whether the evidence exists.
4. **What can you measure without expected answers?** Faithfulness, refusals, similarity of the search, feedback.

## Quick revision

- Search: recall@k, MRR, nDCG. Cheap and exact.
- Answer: faithful, right, refused at the right moment.
- Divide into statements, demand quotations, check them in the code.
- Combination, then diagnosis, then repair.
- Libraries: read their prompts, check their judge.

## Quick self-check

1. Recall@50 is 97 percent, recall@5 only 71. What do you work on?
2. The answer is right, but the passage wasn't found. Is this a success?
3. Faithfulness is 0.98, right answers 0.70. Name two possible causes.

<details>
<summary>Answers</summary>

1. The order: a reranker, or a better one. The candidates are there.
2. No. It comes from the model's own knowledge or from luck, without a source.
3. Outdated or wrong documents, or the search finds the wrong thing and the answer faithfully reproduces it. Wrong labels are also possible.

</details>

## Resources

- [Ragas: available metrics](https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/): definitions with formulas
- [DeepEval](https://deepeval.com/docs/getting-started): evals in the style of pytest
- [Hugging Face cookbook: RAG evaluation](https://huggingface.co/learn/cookbook/rag_evaluation): a complete example

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Evaluating RAG and agents.

**Previous:** [4: LLM as a judge](../topic_01_measuring_quality/04_llm_as_judge.md) · **Next:** [6: Evaluating agents](06_agent_evaluation.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2008_evals_and_observability/topic_02_evaluating_systems/05_rag_evaluation.md)*
