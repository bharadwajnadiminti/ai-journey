# 1: What RAG is and when to use it

**[Topic 1: Search with meaning](../README.md#topic-1-search-with-meaning)** · **Sub-topic 1 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [A first LLM application with simple evals (LLM engineering)](../../06_llm_engineering/topic_03_llm_applications/12_first_llm_app_and_evals.md) · **Next:** [2: Embeddings](02_embeddings.md)

---

## Overview

A language model knows nothing about your company's documents. **Retrieval-augmented generation (RAG)** solves this in a simple way: before the model answers, your application searches for the fitting passages and puts them in the prompt. The model then doesn't answer from memory but from what's in front of it.

**After this sub-topic you can**

- explain the two pipelines of a RAG system
- write a first version in about 40 lines
- decide between RAG, a long context, a tool and fine-tuning
- name the places where RAG systems go wrong
- say what makes the difference between a demo and a product

**Why an AI Engineer needs it:** RAG is the most common kind of AI application in companies, and the most common topic in interviews for this profession. The first version takes an afternoon. A good one takes weeks, and this section shows you why.

## 1. The two pipelines

```mermaid
flowchart TD
    subgraph I["Beforehand: preparing the documents (indexing)"]
        A["Documents"] --> B["Extract the text"] --> C["Divide into chunks"] --> D["Turn each into a vector"] --> E[("Index")]
    end
    subgraph Q["With every question (query)"]
        F["Question"] --> G["Turn into a vector"] --> H["Find similar chunks"] --> K["Build the prompt"] --> L["Model answers<br/>with sources"]
    end
    E --> H
```

**How to read this diagram**

There are two processes that run at completely different times. They only meet at the index.

1. **Beforehand (indexing):** the text is taken out of the documents and divided into chunks. Each chunk becomes a vector, and all of them go into the index. No user is waiting here, so it may take an hour.
2. **With every question (query):** the question becomes a vector, similar chunks are found, a prompt is built, and the model answers. Here, every second counts.

If you change something about the division into chunks, you have to run the first process again completely. If you change the prompt, only the second is affected, and it takes effect immediately.

That's also how you look for mistakes: is the right passage in the index at all? If not, the mistake is in the upper process, and the prompt can't help.

**Indexing** runs in the background, once per document and again when it changes. It's a data pipeline like in [ETL pipelines](../../04_sql_and_data/topic_03_data_pipelines/08_etl_pipelines.md).

**Querying** runs with every question and has to be fast. Searching typically takes 50 to 300 milliseconds, and the model several seconds.

The terms:

- **Chunk**: a piece of a document, for example a section with 200 to 500 tokens.
- **Embedding** or **vector**: a list of numbers that describes the meaning of a text. Texts with a similar meaning have similar numbers ([2: Embeddings](02_embeddings.md)).
- **Index**: a database that quickly finds the most similar vectors.
- **Top-k**: the number of chunks that you fetch, for example 5.

## 2. A first version in 40 lines

So that it runs without a key and without a download, we use a small replacement for the embedding model. It counts words from a few subject areas. A real model does this for thousands of properties that it's learned by itself.

```python
import math
import re

TOPICS = {
    "leave": ["leave", "vacation", "holiday", "holidays", "off", "absence"],
    "money": ["salary", "pay", "paid", "expenses", "refund", "receipts", "cost"],
    "login": ["password", "login", "account", "locked", "vpn", "access"],
    "sick": ["sick", "ill", "illness", "doctor", "certificate"],
}

def embed(text: str) -> list[float]:
    words = re.findall(r"[a-z]+", text.lower())
    counts = [sum(w in group for w in words) + 0.01 for group in TOPICS.values()]
    length = math.hypot(*counts)
    return [c / length for c in counts]

CHUNKS = [
    {"id": "hr-1", "title": "Leave policy", "text": "Every employee gets 24 days of paid leave per year."},
    {"id": "hr-2", "title": "Leave policy", "text": "Unused leave can be carried over until 31 March."},
    {"id": "hr-3", "title": "Illness", "text": "If you are sick for more than 3 days, send a doctor's certificate."},
    {"id": "fin-1", "title": "Travel", "text": "Hand in receipts for expenses within 30 days."},
    {"id": "it-1", "title": "Accounts", "text": "A locked account is opened by IT. Reset the password yourself in the portal."},
]
INDEX = [(embed(c["title"] + " " + c["text"]), c) for c in CHUNKS]

def search(question: str, k: int = 2) -> list[tuple[float, dict]]:
    vector = embed(question)
    scored = [(sum(a * b for a, b in zip(vector, v)), c) for v, c in INDEX]
    return sorted(scored, key=lambda x: -x[0])[:k]

for score, chunk in search("How many vacation days do I have?"):
    print(round(score, 2), chunk["id"], chunk["text"])
```

```text
1.0 hr-2 Unused leave can be carried over until 31 March.
0.9 hr-1 Every employee gets 24 days of paid leave per year.
```

The question says "vacation" and the document says "leave". A search for words would find nothing. That's the point of searching by meaning.

You can also see the first weakness: the chunk with the actual answer is only in second place. With `k=1`, the answer would be wrong. We'll come back to this in [5: Hybrid search and reranking](../topic_02_better_retrieval/05_hybrid_search_reranking.md).

Now the prompt and the call:

```python
def build_prompt(question: str, chunks: list[dict]) -> str:
    documents = "\n".join(f'<document id="{c["id"]}" title="{c["title"]}">{c["text"]}</document>' for c in chunks)
    return (f"<documents>\n{documents}\n</documents>\n\n"
            "Answer the question only from the documents. Give the id of the document used in square brackets.\n"
            f"If the answer isn't in them, say: I can't find that in the documents.\n\nQuestion: {question}")

def answer(question: str, generate) -> str:
    chunks = [c for _, c in search(question)]
    return generate(build_prompt(question, chunks))

print(build_prompt("How many vacation days do I have?", [c for _, c in search("How many vacation days do I have?")]))
```

```text
<documents>
<document id="hr-2" title="Leave policy">Unused leave can be carried over until 31 March.</document>
<document id="hr-1" title="Leave policy">Every employee gets 24 days of paid leave per year.</document>
</documents>

Answer the question only from the documents. Give the id of the document used in square brackets.
If the answer isn't in them, say: I can't find that in the documents.

Question: How many vacation days do I have?
```

`generate` is the call from [Calling LLM APIs](../../06_llm_engineering/topic_01_llm_foundations/02_calling_llm_apis.md). A real model answers: *You have 24 days of paid leave per year [hr-1].*

That's all. Everything else in this section makes one of these steps better.

## 3. RAG, long context, tool or fine-tuning?

| The model lacks ... | Solution |
|---|---|
| knowledge from many documents | **RAG** |
| knowledge from one or a few documents | Send them completely (**long context**), with prompt caching |
| a current value: balance, stock, price | A **tool** that asks the system ([Tool calling](../../06_llm_engineering/topic_02_prompts_and_context/07_tool_calling.md)) |
| a sum over many rows: "revenue in May" | A **query** in the database, for example text-to-SQL ([11: Advanced RAG](../topic_03_production_rag/11_advanced_rag.md)) |
| a certain style, format or behaviour | First the prompt, then perhaps **fine-tuning** ([Fine-tuning, RAG or a better prompt](../../14_fine_tuning_and_llmops/topic_01_fine_tuning/01_when_to_fine_tune.md)) |

The most common misunderstanding: "We'll train the model with our documents." Fine-tuning changes how a model behaves. It's a poor way of storing facts: they can't be corrected or deleted individually, there's no source, and access rights aren't possible. For knowledge that changes, RAG is the right way.

Windows with a million tokens don't make RAG superfluous either. 10,000 documents don't fit in, every question would be expensive and slow, and everybody would see everything. But for a manual of 60 pages, leaving out the search is often the better decision.

```mermaid
flowchart TB
    A{"What does the model lack?"} -->|"facts from many documents"| R["RAG"]
    A -->|"facts from one or a few"| L["long context, with caching"]
    A -->|"a current value"| T["a tool"]
    A -->|"a style or a fixed way<br/>of answering"| F["prompt with examples,<br/>later perhaps fine-tuning"]
```

**How to read this diagram**

Begin at the top with the question of what the model lacks.

1. **Facts from many documents:** RAG. It picks out the few that fit the question.
2. **Facts from one or a few documents:** send them completely and use the cache. No search is needed.
3. **A current value,** such as an account balance or the status of an order: a tool that asks the real system. A document would be out of date.
4. **A style or a fixed way of answering:** a prompt with examples. If this isn't enough, perhaps fine-tuning.

The most common misunderstanding concerns the last one: "We'll train the model with our documents." Fine-tuning teaches it **how** to answer, but it's a bad way of teaching facts. And with every change in the documents, you'd have to train again.

## 4. Where it goes wrong

If an answer is wrong, the cause is in one of these places:

```mermaid
flowchart LR
    A["1. Not in the<br/>documents"] --> B["2. Badly read<br/>or divided"] --> C["3. Not found"] --> D["4. Found, but<br/>too far down"] --> E["5. In the prompt,<br/>but overlooked"] --> F["6. Misunderstood<br/>or added to"]
```

**How to read this diagram**

A wrong answer can arise at six places. They're in the order in which the data passes through them, from left to right. When you're looking for a mistake, start on the left.

1. **It's not there.** Nobody has ever written it down. No technology helps, except an honest "I can't find it".
2. **Badly read.** The table in the PDF became a jumble of numbers, or the chunk ends in the middle of the sentence ([3: Loading and chunking documents](03_chunking.md)).
3. **Not found.** Question and text are worded too differently, or it's a product number ([5: Hybrid search and reranking](../topic_02_better_retrieval/05_hybrid_search_reranking.md)).
4. **Too far down.** It's in place 12, and you use 5.
5. **Overlooked.** There are 20 passages in the prompt ([Context engineering](../../06_llm_engineering/topic_02_prompts_and_context/05_context_engineering.md)).
6. **Misunderstood.** The model combines two rules that don't belong together ([7: Prompts, sources and refusals](../topic_02_better_retrieval/07_rag_answers.md)).

Points 1 to 4 have nothing to do with the language model. In most projects, that's more than half of the mistakes. **So always check first whether the right passage was in the prompt at all.** If not, no better model helps.

```python
def diagnose(needed: str, found: list[str], in_prompt: list[str], answer_ok: bool) -> str:
    if needed not in [c["id"] for c in CHUNKS]:
        return "not in the documents"
    if needed not in found:
        return "search: not found"
    if needed not in in_prompt:
        return "ranking: found, but too far down"
    return "ok" if answer_ok else "generation: it was in the prompt"

print(diagnose("hr-1", ["hr-2", "hr-1", "fin-1"], ["hr-2"], answer_ok=False))    # ranking: found, but too far down
```

## 5. From a demo to a product

The 40 lines work with five sentences. With 50,000 documents, questions come up that this section answers one after the other:

| Question | Sub-topic |
|---|---|
| Which embedding model? | [2: Embeddings](02_embeddings.md) |
| How do I divide documents? | [3: Loading and chunking documents](03_chunking.md) |
| Where do I store vectors? | [4: Vector databases](04_vector_databases.md) |
| Why doesn't it find the right one? | [5: Hybrid search and reranking](../topic_02_better_retrieval/05_hybrid_search_reranking.md), [6: Query rewriting](../topic_02_better_retrieval/06_query_transformation.md) |
| How do I prevent inventions, and how do I show sources? | [7: Prompts, sources and refusals](../topic_02_better_retrieval/07_rag_answers.md) |
| Who may see what? What if a document is deleted? | [10: Permissions, updates and deletion](../topic_03_production_rag/10_permission_aware_rag.md) |
| How do I know whether it's good? | [Evaluating RAG](../../08_evals_and_observability/topic_02_evaluating_systems/05_rag_evaluation.md) |

## How an AI Engineer uses this

The first meeting for a project "chat with our documents". Before talking about models, you ask:

1. **Which questions?** Ask for 30 real ones, with answers. Without these, you can neither build nor measure.
2. **Which documents?** How many, in what format, how often do they change, who's responsible for them? Are there several versions?
3. **Who may see what?** If the answer is "that's complicated", this is the most important topic of the project.
4. **What happens with a wrong answer?** A hint in the intranet, or information for customers with legal consequences?
5. **How do people find it today?** Perhaps a better search without a language model is enough.

With the 30 questions, you then check by hand whether the answers are in the documents at all. In many projects, they're missing for 10 to 20 percent of the questions. It's good to know this before the first line of code, and not after the presentation.

## Common mistakes

- Beginning with the choice of the vector database.
- Taking a larger model, although the search is the problem.
- No answer for "it isn't in the documents".
- Forgetting access rights and adding them at the end.
- Using RAG for sums and statistics. "How many contracts end in May?" isn't a question of similarity.
- Judging with five questions of your own.

## Interview questions with answers

**Question 1: Explain RAG and when you would use it.**

**Answer:** RAG searches for fitting passages for a question in my own documents and gives them to the model, so that it answers from them and can name sources. There are two pipelines: preparing the documents (read, divide, embed, store) and querying (embed the question, search, build the prompt, answer). I use it when the knowledge is in many documents, changes, or has access rights. For a few pages, I send everything. For current values, I use a tool, and for style, the prompt or fine-tuning.

**Why it matters:** The first question in nearly every interview. The good part of the answer is when you would **not** use it.

**Real example:** An insurance company wanted RAG for "What's my balance?". That needed a query of the system. For "What does my contract cover?", RAG was right.

**Follow-up:** Does RAG prevent hallucinations? **Answer:** It reduces them, because the facts are there. But the model can misread them or fill gaps. That's why I demand sources, allow "I don't know" and measure.

---

**Question 2: Your RAG system gives wrong answers. How do you proceed?**

**Answer:** I take wrong cases and check, for each, where it broke: Is the information in the documents? Is it readable in the chunks? Is it in the search results? Did it get into the prompt? Only then do I look at the answer. I count the causes and begin with the most frequent one. For the search, I measure recall@k separately from the quality of the answer.

**Why it matters:** The method shows whether you can find mistakes systematically, instead of changing models or prompts at random.

**Real example:** Of 50 wrong answers, 28 were problems of the search, 9 were missing documents, 8 were tables that had been badly read, and only 5 were the model.

**Follow-up:** What do you do if the search is the problem? **Answer:** Look at examples. Are exact terms missing? Then a hybrid search. Is it far down? Reranking. Is the question incomplete, because it refers to the history? Rewriting it.

### More questions, short answers

1. **What's a chunk?** A piece of a document that's searched for and inserted as a unit.
2. **What does top-k mean?** The k most similar chunks.
3. **Which part determines the waiting time?** Usually the model, not the search.
4. **Can RAG work without vectors?** Yes. The search can also be a full-text search or a database. What matters is that the right thing is found.

## Quick revision

```text
Indexing:  documents -> text -> chunks -> vectors -> index
Query:     question -> vector -> top-k -> prompt -> answer with sources
```

- For knowledge that's extensive, changing or protected.
- Not for sums, current values or style.
- For wrong answers: was the passage in the prompt?
- First collect 30 real questions with answers.

```mermaid
flowchart LR
    subgraph I["once per document"]
        D["read"] --> C["divide"] --> E["embed"] --> X[("index")]
    end
    subgraph Q["with every question"]
        A["question"] --> S["search"] --> R["rerank"] --> P["prompt with<br/>3 to 8 passages"] --> M["answer<br/>with sources"]
    end
    X --> S
```

**How to read this diagram**

This is the whole of RAG in one picture, for revision. At the top is what happens once per document, and at the bottom what happens with every question.

1. **At the top:** read, divide, embed, store in the index.
2. **At the bottom:** question, search, rerank, build a prompt with 3 to 8 passages, answer with sources.
3. **The line between them** is the index. It's filled by the upper one and read by the lower one.

Test yourself: go through each box and say what can go wrong there. Reading: the columns of a table are mixed up. Dividing: a fact is cut in two. Searching: an abbreviation isn't found. Prompt: too many passages. Answer: a source is invented. If you can do this freely, you can also answer the typical interview question about RAG.

## Quick self-check

1. "How many support tickets did we have last week?" Is this a case for RAG?
2. The right passage was in the prompt, and the answer was wrong anyway. Where do you look?
3. A company has a single handbook of 40 pages. What do you suggest?

<details>
<summary>Answers</summary>

1. No. It's a count in the database. A search for similar texts can't count.
2. At the prompt and the generation: too many passages, contradictions, unclear instructions, or a model that's too weak.
3. Send the whole handbook with every question, with prompt caching. No search, no chunks, and nothing can be missed.

</details>

## Resources

- [The original RAG paper](https://arxiv.org/abs/2005.11401): where the name comes from
- [Anthropic: contextual retrieval](https://www.anthropic.com/engineering/contextual-retrieval): a good overview with measurements
- [LangChain: retrieval](https://docs.langchain.com/oss/python/langchain/retrieval): terms and building blocks

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Search with meaning.

**Previous:** [A first LLM application with simple evals (LLM engineering)](../../06_llm_engineering/topic_03_llm_applications/12_first_llm_app_and_evals.md) · **Next:** [2: Embeddings](02_embeddings.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2007_rag/topic_01_retrieval_basics/01_rag_overview.md)*
