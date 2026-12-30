# 24: Embeddings, Semantic Search, Hybrid Search and Reranking

**[Topic 5: Vector databases and RAG on AWS](../README.md#topic-5-vector-databases-and-rag-on-aws)** · **Sub-topic 24 of 42** · [All topics](../README.md) · [Exercises for Topic 5](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [23: Aurora PostgreSQL and pgvector](23_aurora_pgvector.md) · **Next:** [25: Production RAG Architecture](25_production_rag_aws.md)

---

## PART A: Topic Overview

### Why the search decides everything

You've built a RAG system. Someone asks a question, and the answer is wrong. What do most people do? They change the prompt or try a larger model. Often, that doesn't help at all, because the model never saw the right text passage. The search didn't find it.

An LLM in a RAG system is like a colleague to whom you give five printed pages and say: "Answer with these." If the information isn't on these pages, even the smartest colleague can only guess or say "I don't know".

This topic is about how you find the right pages. In [17: Embeddings](../topic_04_bedrock/17_bedrock_embeddings.md), [22: OpenSearch](22_opensearch_vector_engine.md) and [23: Aurora and pgvector](23_aurora_pgvector.md), you got to know the individual tools: embeddings, OpenSearch and pgvector. Now you learn how to combine them, and in which order.

### The tools at a glance

There are six things you can do to improve a search. Each solves a **different** problem:

**Searching by meaning** finds texts that say the same thing in other words.

**Searching by words** finds exact names, codes and numbers.

**Hybrid search** combines the two.

**Reranking** looks more closely at the best 30 results and puts them in a better order.

**Rewriting the question** makes a clear question out of an unclear one.

**Filtering** limits the search from the beginning to the documents that matter or that are allowed.

You don't need all of them. Each costs time and money. The skill is in recognising what's wrong and then choosing the right tool.

### How do you recognise what's wrong?

Take 30 questions with bad answers and look at the passages that were found. You'll see one of these patterns:

| What you see | What helps |
|---|---|
| A code or name from the question wasn't found | Hybrid search |
| The right passage is there, but at place 14 | Reranking |
| "And for Pune?" finds something completely different | Rewriting the question |
| The rule of the wrong country or year was found | Filtering |
| The passage is right, but the decisive sentence is just before it | Larger sections or a different way of dividing |
| Five almost identical passages, and other aspects are missing | Removing duplicates |
| The information isn't in any document | No technology helps here. The document has to be written |

This table is perhaps the most useful thing in this topic. In interviews, too, it's better to say "First, I'd look at what kind of mistake it is" than "I'd use a reranker."

### What it's worth

A better search has several effects at once. The answers become more correct. The model invents less, because it has the facts in front of it. And because three good passages are enough instead of ten mediocre ones, the prompt becomes shorter, so each answer is cheaper and faster.

---

## PART B: Important Concepts, Explained One at a Time

### 1. Searching by meaning: strengths and weaknesses

You know the principle: the question becomes a vector, and the most similar vectors are found. This works brilliantly for questions in everyday language.

It fails at three kinds of questions:

- **Codes and numbers.** "PX-2041" and "PX-2014" are almost the same for an embedding, but they may be two completely different medicines.
- **Rare names.** The model has never seen the name of your internal project.
- **Negation.** "Which contracts **don't** have a notice period?" is very similar to "Which contracts have a notice period?"

You should know these weaknesses, because they show up in every company.

### 2. Searching by words

The word search with BM25 ([22: OpenSearch](22_opensearch_vector_engine.md)) is exactly the opposite. It finds "PX-2041" without error but doesn't know that "salary" and "pay" mean the same.

Many beginners consider it old-fashioned. But with technical documentation, it's often **better** than the search for meaning. Always test it as a comparison.

### 3. Combining both with RRF

How to make one list out of two was already explained in [22: OpenSearch](22_opensearch_vector_engine.md). The easiest way is **Reciprocal Rank Fusion**. Only the place counts:

```python
def rrf(result_lists: list[list[str]], k: int = 60) -> list[str]:
    scores: dict[str, float] = {}
    for results in result_lists:
        for rank, doc_id in enumerate(results, start=1):
            scores[doc_id] = scores.get(doc_id, 0) + 1 / (k + rank)
    return sorted(scores, key=scores.get, reverse=True)
```

Let's calculate an example. Document A is at place 1 for words and isn't found by meaning at all. It gets 1/61 = 0.0164. Document B is at place 3 in both. It gets 1/63 + 1/63 = 0.0317. B wins. That makes sense: if two different procedures consider something good, it probably is.

The 60 is a proven value that ensures that place 1 doesn't count much more than place 2. You rarely have to change it.

### 4. Reranking: looking more closely

Why isn't the first search precise enough? With embeddings, the question and each text are turned into numbers **separately**. When the text was processed, nobody knew the question yet. So its vector is a general description.

A **reranker** is a different kind of model. It reads the question and the text **together** and gives a score: "How well does this text answer this question?" It can recognise that the text mentions the right medicine but is about storage and not dosage.

Why don't you use it for everything? Because it's slow. It has to read each text again with each question. With a million texts, that would take hours.

So you work in **two stages**. The first is wide and quick: get 30 to 50 candidates out of a million. The second is narrow and precise: sort these 50 and take the best five.

You need to know the technical terms for interviews: the embedding model is called a **bi-encoder**, because it reads both separately. The reranker is called a **cross-encoder**, because it reads both together.

### 5. Rerankers on AWS

In Bedrock, there's the **Rerank API** with models from Amazon and Cohere. You send the question and the texts, and get back an order with scores.

But look at the Region. At the time of writing, these models are available only in some Regions, and **Mumbai isn't one of them**. If your data has to stay in India, you can't simply call them. You then run an open reranking model yourself, for example on SageMaker ([sub-topic 30](../topic_07_sagemaker/30_sagemaker_overview.md)). Such a model is small compared with an LLM.

You can also ask a small LLM: "Sort these ten texts by how well they answer the question." That works, but it's usually slower and more expensive than a specialised model.

### 6. A limit instead of a fixed number

"Take the best five" has a disadvantage: there are always five, even if none of them fits. The model then gets five wrong texts and tries to make an answer out of them.

So use a **threshold** too: "Only those with a score above 0.4." If nothing is left, your application says, "I couldn't find anything about this." This one measure prevents a large part of invented answers. You determine the value with real examples.

```text
always the best five      0.92  0.88  0.21  0.15  0.09      three wrong texts go into the prompt
only above 0.4            0.92  0.88                        two texts that fit
question off topic        0.18  0.12  0.08                  nothing left: "I couldn't find anything about this."
```

**How to read this diagram**

The numbers are the scores of the passages found, from the best to the worst.

1. **Always the best five:** two passages fit well (0.92 and 0.88). The other three hardly fit, but they go into the prompt nevertheless. They cost tokens and confuse the model.
2. **Only above 0.4:** the two good ones remain. The prompt is shorter, and the answer is better.
3. **A question off topic**, for example about the weather: all the scores are low. With the limit, nothing remains, and your application can honestly say, "I couldn't find anything about this." Without it, the model would've received three wrong passages and tried to make an answer out of them.

The value 0.4 is only an example. Each embedding model has different scores. So take 30 real questions, look at the scores of right and wrong passages, and put the limit in between.

### 7. Rewriting the question

In a chat, people write like this:

- "What are the rules for working from home?"
- "And for Pune?"

If you search for "And for Pune?", you find everything possible about Pune. The question is understandable only with the one before it.

The solution: a small, quick model gets the last few messages and rewrites the question so that it can be understood on its own: "What are the rules for working from home at the Pune location?" You search with **this** one.

This is necessary in almost every chatbot. It costs one additional call, so take a small model. And with the first question of a conversation, you can skip it.

Be careful: the model may change the meaning. That's why many teams search with both, the original and the rewritten question, and combine the results.

### 8. Dividing difficult questions

"What changed in the travel policy between 2025 and 2026?" is actually two questions. A single search will probably find passages from only one of the years.

You let a model divide it: "Travel policy 2025" and "Travel policy 2026". You search for both and give the LLM both results. This is called **decomposition**.

A related method is to have three different wordings created and to search with all of them. This helps if the users and documents use very different words.

There's also an unusual trick called **HyDE**. You let the model invent an answer and search with it. The invented answer may be wrong. But it sounds like a document and therefore is often closer to the real one than the short question. Try it if simple means aren't enough.

### 9. Filtering: two purposes that you must not mix up

**For better results.** The user asks about "the policy from 2026". A model recognises the year and sets the filter `year = 2026`. If it makes a mistake here, the result is worse but not dangerous.

**For permissions.** The user may see only documents for their department. This filter must come from the login. A model must **never** decide on it, because it could be persuaded.

In your code, these should be two separate things. The permission filter is always there. The other one can only make the selection **smaller**, never larger.

### 10. The surroundings of a match

Sometimes, the search finds the right sentence, but the model needs the context. There are several ways:

- **Return the parent section:** search with small pieces, and give the model the whole section.
- **Add the neighbours:** also take the chunk before and after it.
- **Put the heading at the front:** each chunk begins with the title of the document and section.
- **Add a description:** an LLM writes a sentence for each chunk when loading, saying what it's about and where it belongs. This costs money once but can clearly improve the search.

The third is almost free and is worth it nearly always.

```text
document     [ 1 ][ 2 ][ 3 ][ 4 ][ 5 ][ 6 ][ 7 ]
found                       [ 4 ]
sent                   [ 3 ][ 4 ][ 5 ]                     the neighbours give the context
```

**How to read this diagram**

The three lines show the same document, divided into seven chunks.

1. **The first line** is the complete document.
2. **"Found":** the search returns chunk 4. The sentence with the answer is in it.
3. **"Sent":** the model receives chunk 4 **and** its neighbours 3 and 5.

Why the neighbours? Chunk 4 perhaps says, "In this case, it's 10 days." In which case? That's in chunk 3. And the exception to it is in chunk 5. Without the neighbours, the model gives half an answer, and it even sounds convincing.

**What you need for it:** store the document and the position with each chunk. Then you can simply fetch position - 1 and position + 1. This costs you some more tokens, but the search itself remains as precise as before.

### 11. Too much of the same

If your documents contain five versions of the same guideline, you may get the same paragraph five times. Four of your five places are wasted.

Clean up when loading: remove duplicates and mark old versions. In addition, there's a procedure called **MMR**. It selects results that fit the question but are **different** from each other.

### 12. How do you measure a search?

You need a list of questions for which you know which passage contains the answer. Then you calculate:

**Recall@5:** for how many percent of the questions is the right passage among the first five? This is the most important number. What isn't found can't be answered.

**Precision@5:** how many of the five passages are really useful? A low value means that the model gets much unnecessary text.

**MRR:** how far up is the first correct match, on average? At place 1, there's one point, at place 2 half a point, at place 4 a quarter.

These numbers need **no LLM**. You can calculate them in seconds, as often as you like and for free. That's why you improve the search first, on its own, before you look at the answers.

### 13. Time is limited too

Each step costs time. A rough idea of the order of magnitude: embedding the question and searching take some tens of milliseconds each. A reranker takes a few hundred. Rewriting the question with an LLM takes half a second or more. Then comes the answer.

If the user should see the first word after two seconds, you can't do everything. Measure each step separately, and leave out what doesn't bring a measurable improvement. Some things can run at the same time, for example the search by words and by meaning.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: First wide, then narrow

```mermaid
flowchart LR
    Q["Question"] --> RW["Rewrite<br/>(only in a chat)"]
    RW --> D["Search by meaning<br/>40 results"]
    RW --> S["Search by words<br/>40 results"]
    D --> F["Combine"]
    S --> F
    F --> R["Reranker<br/>looks more closely"]
    R --> T["The best 5<br/>above the limit"]
    T --> L["LLM answers"]
```

**How to read this diagram**

Read from left to right, and pay attention to how the number of texts gets smaller.

1. **Rewrite:** in a chat, "And for contractors?" becomes "How many days of leave do contractors get?" Without a chat, this step isn't needed.
2. **Two searches at the same time**, by meaning and by words. Each returns 40 results.
3. **Combine:** one list is made out of the two.
4. **Reranker:** a model reads each candidate together with the question and gives an exact score.
5. **The best 5** that are above the limit remain. The LLM only gets these.

From left to right, there are fewer and fewer texts, and each is examined more thoroughly. A million become 80, then 5. The fast methods go first because they have to look at everything. The slow and precise one only gets what's left. Only the last five cost you tokens with the LLM.

Official reference: [Use a reranker model in Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/rerank-use.html)

### Diagram 2: Reading separately or together

```mermaid
flowchart TB
    subgraph A["Embedding model: separately"]
        Q1["Question"] --> V1["Numbers"]
        D1["Text"] --> V2["Numbers<br/>(calculated in advance)"]
        V1 --> C["Compare"]
        V2 --> C
    end
    subgraph B["Reranker: together"]
        P["Question + text"] --> M["Model reads both"] --> S["Score"]
    end
```

**How to read this diagram**

Both boxes answer the same question: does this text fit the question? But they do it in different ways.

1. **Above, the embedding model:** the question and the text are turned into numbers **separately**. Then the numbers are compared. The numbers for the text have been calculated long before anybody asks. That's why the search through a million texts is so fast.
2. **Below, the reranker:** the question and the text go into the model **together**. It reads both and sees, for example, that the text is about the exception and not about the rule. Nothing can be prepared, because the question isn't known beforehand.

So the first is fast but superficial, and the second is slow but precise. That's exactly why you use both one after the other: the first for the million, the second for the best 50.

Official reference: [Supported Regions and models for reranking in Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/rerank-supported.html)

---

## PART D: AI Engineering Use Case

### The business problem

A pharmaceutical company has 120,000 internal instructions and regulations. Its scientists ask an assistant questions. They contain codes such as "PX-2041", legal references such as "21 CFR Part 11" and normal language. The first version uses only the search for meaning. The users complain: it often doesn't find what they know exists.

### The design

```mermaid
flowchart TB
    U["Scientist, signed in"] --> API["Search service"]
    API --> RW["Small model: rewrite<br/>follow-up questions"]
    RW --> OS["OpenSearch: words + meaning<br/>filter: location and role"]
    OS -->|"50 candidates"| RR["Reranker"]
    RR -->|"up to 6 above the limit"| LLM["Large model answers<br/>with sources"]
    API -.->|"record every step"| LOG["Logs for evaluation"]
```

**How to read this diagram**

Follow the question of a scientist from top to bottom.

1. They're signed in. The search service knows their location and their role.
2. A **small** model rewrites follow-up questions so that they can be understood by themselves. For this easy job, the small one is enough.
3. OpenSearch looks for words and meaning at the same time. The filter by location and role applies during the search.
4. 50 candidates come back. The reranker sorts them, and at most 6 above the limit remain.
5. The large model writes the answer from them, with sources.

**The dotted arrow:** the service records each step, so what the rewritten question was, which 50 were found, and which 6 remained. If an answer is wrong, you can see where the right document was lost: not found at all, or thrown out by the reranker. Without these logs, you'd have to guess.

### Building it, step by step, and measuring each time

**Step 0: make it measurable.** The team asks ten scientists for 20 questions each that they really had, with the document in which the answer is. After removing duplicates, 180 questions remain. The first measurement: in 61 percent of cases, the right passage is among the first five.

**Step 1: read the mistakes.** They look at the 70 failed questions. In 38 of them, there was a code or a legal reference. So they add the search by words and combine it with RRF. New value: 79 percent.

**Step 2: read the mistakes again.** 38 questions still fail. In 22 of them, the right passage **was** found, but at place 8 to 30. This is the typical case for a reranker. New value: 91 percent.

**Step 3: follow-up questions.** The test questions so far were all single ones. In reality, people chat. The team adds 60 short conversations. For follow-up questions, the value is only 54 percent. With rewriting, it rises to 88.

| Version | Right passage among the first 5 | Time for the search |
|---|---|---|
| Only meaning | 61 % | 150 ms |
| + words | 79 % | 190 ms |
| + reranker | 91 % | 520 ms |

(The numbers are an example. Yours will be different. But **create a table like this**. It's the best argument in any meeting and in any interview.)

**Step 4: decide what's worth it.** The reranker costs 330 milliseconds. For scientists who otherwise search for ten minutes, that's no question. For an autocomplete function in a search field, it would be too slow.

### Where does the reranker run?

The documents are confidential and must stay in the approved Region. As Bedrock doesn't offer a reranker there, the team runs an open model on SageMaker. An important lesson: they'd checked this **before** promising the function.

### What can go wrong

**The reranker doesn't respond.** Then the application simply uses the order after combining. The answers are slightly worse, but the system works. An alarm informs the team.

**The rewriting changes a code.** From "PX-2041", the small model makes "PX 2041". So the team always searches with the original question as well.

**Nothing is above the limit.** The assistant says: "I found no document about this", and offers a form. After a month, these cases show the company which instructions are missing.

---

## PART E: Integration with AI Engineering Technologies

### Bedrock Rerank API

```python
import boto3

RERANK_REGION = "us-west-2"     # a Region where your chosen reranker is offered and allowed for your data
agent_rt = boto3.Session(profile_name="learn").client("bedrock-agent-runtime", region_name=RERANK_REGION)
RERANK_ARN = f"arn:aws:bedrock:{RERANK_REGION}::foundation-model/amazon.rerank-v1:0"

def rerank(query: str, docs: list[str], top_n: int = 5) -> list[tuple[float, str]]:
    resp = agent_rt.rerank(
        queries=[{"type": "TEXT", "textQuery": {"text": query}}],
        sources=[{"type": "INLINE", "inlineDocumentSource": {"type": "TEXT", "textDocument": {"text": d}}}
                 for d in docs],
        rerankingConfiguration={"type": "BEDROCK_RERANKING_MODEL", "bedrockRerankingConfiguration": {
            "numberOfResults": top_n, "modelConfiguration": {"modelArn": RERANK_ARN}}},
    )
    return [(r["relevanceScore"], docs[r["index"]]) for r in resp["results"]]
```

### Reciprocal Rank Fusion in Python (works across any two retrievers)

```python
def rrf(result_lists: list[list[str]], k: int = 60, top_n: int = 40) -> list[str]:
    scores: dict[str, float] = {}
    for results in result_lists:
        for rank, doc_id in enumerate(results, start=1):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank)
    return [d for d, _ in sorted(scores.items(), key=lambda x: -x[1])[:top_n]]

# fused = rrf([dense_ids, bm25_ids])
```

### Query rewriting with history (Converse)

```python
rt = boto3.Session(profile_name="learn").client("bedrock-runtime", region_name="ap-south-1")

def rewrite(history: list[str], question: str) -> str:
    convo = "\n".join(history[-6:])
    prompt = (f"Conversation so far:\n{convo}\n\nRewrite the last question as a standalone search query. "
              f"Keep codes and names exactly. Return only the query.\nLast question: {question}")
    r = rt.converse(modelId="in.anthropic.claude-haiku-5-5",
                    messages=[{"role": "user", "content": [{"text": prompt}]}],
                    inferenceConfig={"maxTokens": 1000})
    return "".join(b["text"] for b in r["output"]["message"]["content"] if "text" in b).strip()
```

### MMR diversification (simple)

```python
def mmr(query_vec, cand_vecs, cand_ids, k=5, lam=0.7):
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))          # vectors normalised
    selected = []
    while cand_ids and len(selected) < k:
        def score(i):
            rel = dot(query_vec, cand_vecs[i])
            red = max((dot(cand_vecs[i], cand_vecs[j]) for j in selected), default=0)
            return lam * rel - (1 - lam) * red
        best = max(range(len(cand_ids)), key=lambda i: score(i) if i not in selected else -1e9)
        selected.append(best)
        if len(selected) == len(cand_ids):
            break
    return [cand_ids[i] for i in selected]
```

### Evaluating retrieval (recall@k and MRR)

```python
def evaluate(retriever, cases: list[dict], k: int = 5) -> dict:
    hits, rr = 0, 0.0
    for c in cases:                                 # {"question": ..., "relevant_ids": [...]}
        ids = retriever(c["question"])[:k]
        ranks = [i + 1 for i, d in enumerate(ids) if d in c["relevant_ids"]]
        hits += bool(ranks)
        rr += 1 / ranks[0] if ranks else 0
    n = len(cases)
    return {"recall@k": round(hits / n, 3), "mrr": round(rr / n, 3)}
```

Run it for dense, hybrid, hybrid+rerank and keep the table in your repo.

### Knowledge Bases with hybrid + reranking

```python
kb = boto3.client("bedrock-agent-runtime", region_name="<kb-region>")
kb.retrieve(knowledgeBaseId="<KB_ID>", retrievalQuery={"text": "PX-2041 storage temperature"},
            retrievalConfiguration={"vectorSearchConfiguration": {
                "numberOfResults": 20,
                "overrideSearchType": "HYBRID",
                "rerankingConfiguration": {"type": "BEDROCK_RERANKING_MODEL",
                    "bedrockRerankingConfiguration": {"numberOfRerankedResults": 5,
                        "modelConfiguration": {"modelArn": "<reranker-model-arn>"}}}}})
```

(Hybrid depends on the vector store; reranking depends on model/Region support.)

### LangChain / LangGraph

- LangChain: `EnsembleRetriever` (weighted RRF over a BM25 retriever and a vector retriever), `ContextualCompressionRetriever` with a reranker, `MultiQueryRetriever`, `ParentDocumentRetriever`, `max_marginal_relevance_search`.
- LangGraph: nodes for rewriting, retrieving and grading, and then either rewriting again or generating; this "corrective RAG" loop stops after N attempts.

### FastAPI and Docker

Expose `/retrieve` returning chunks, scores and ranks per stage (debug mode) so you can inspect failures; run dense and BM25 searches concurrently with `asyncio.gather` or threads.

---

## PART F: Practical Implementation

> **Cost:** embeddings and a few rerank calls cost very little. Reranking is billed per query (and documents) on supported models; LLM rewriting costs tokens. Reuse the local pgvector ([sub-topic 23](23_aurora_pgvector.md)) or a short-lived OpenSearch collection ([sub-topic 22](22_opensearch_vector_engine.md)) to avoid idle costs.

### 1. Prerequisites

A vector store with sample data (local pgvector is easiest), 30 to 50 labelled questions with relevant chunk IDs, access to a reranker in some Region (or skip that step).

### 2. Experiment plan (the core skill)

1. **Baseline:** dense top-5. Measure recall@5 and MRR.
2. **Hybrid:** add BM25/full-text; fuse with RRF. Measure.
3. **Rerank:** retrieve 30 with hybrid, rerank to 5. Measure the quality and the latency.
4. **Query rewriting:** for follow-up questions only. Measure.
5. **Chunking variants:** 300 vs 800 tokens; with contextual headers. Measure.
6. Record a results table with quality, latency and cost per query.

### 3. Console

- Look in the model catalog of the Bedrock console to see in which Regions a reranker is available.
- Knowledge Base test panel: toggle hybrid search and reranking (if available) and compare retrieved chunks.

### 4. CLI

```powershell
aws bedrock list-foundation-models --region us-west-2 --profile learn `
  --query "modelSummaries[?contains(modelId,'rerank')].modelId"
```

### 5. Project structure

```
retrieval-lab/
├── retrievers/dense.py, bm25.py, hybrid.py
├── rerank.py
├── rewrite.py
├── data/eval_cases.jsonl
├── evaluate.py              # recall@k, MRR, latency per configuration
└── results.md               # your table of findings
```

### 6. IAM

`bedrock:InvokeModel` on embedding/rewrite models; `bedrock:Rerank` plus `bedrock:InvokeModel` on the reranker model ARN (check the Rerank docs for the exact actions your setup needs); read access to the vector store.

### 7. Network and data residency

Cross-Region reranking sends query and chunk text to another Region. Get approval for the data classification, or self-host a reranker (SageMaker, [31: SageMaker training and inference](../topic_07_sagemaker/31_sagemaker_workloads.md)) in your Region.

### 8. Security best practices

Filters from auth, never from the model alone; log queries carefully (they may contain PII); validate LLM-extracted filters against an allow-list of fields/values.

### 9. Common errors

| Error | Cause | Fix |
|---|---|---|
| `ValidationException` on Rerank | Model not in Region, too many sources, wrong ARN | Check supported Regions/limits |
| Hybrid results worse than dense | Bad weights; BM25 analyser mismatch (language) | Tune weights or use RRF; check analysers |
| Rewrite drops codes | Prompt doesn't preserve exact tokens | Instruct to keep codes; add original query as extra search |
| Recall improves but answers don't | Generation/prompt issue or too many chunks | Evaluate generation separately |

### 10. Debugging

For each failing question log: rewritten query, filters, dense ranks, BM25 ranks, fused ranks, reranker scores. Most fixes are obvious once you see where the right chunk fell out.

### 11. Cost

Rerank only the top 20 to 50; skip rewriting for first-turn questions; cache query embeddings and rerank results for popular queries; small models for rewriting.

### 12. Cleanup

Delete any temporary OpenSearch collections or Aurora clusters used; local Docker containers can stay.

### Development vs production

| Dev | Prod |
|---|---|
| Dense top-5 | Hybrid + rerank + thresholds |
| Eyeballing results | Labelled evaluation set + metrics in CI |
| No stage logging | Per-stage traces and latency |
| Single Region | Data-residency-aware reranker choice |

---

## PART G: Interview Preparation

**Question 1: What is hybrid search and why does it improve RAG?**

**Answer:**
Hybrid search combines dense semantic search (embeddings + ANN) with sparse keyword search (BM25) and fuses the results, using weighted normalised scores or reciprocal rank fusion. Dense search handles paraphrases and synonyms but struggles with exact tokens like product codes, error IDs, names and numbers; BM25 handles those precisely but misses meaning. Combining them raises recall across both query types, which reduces cases where the right chunk never reaches the LLM.

**Why:**
A standard production RAG improvement.

**Real-world example:**
A pharma assistant improved recall@5 on queries containing drug codes after adding BM25 with RRF.

**Possible follow-up question:**
How do you choose fusion weights?

**Follow-up answer:**
Empirically on a labelled evaluation set: grid-search weights (or compare to RRF) and pick the best recall/MRR; optionally different weights for code-like versus natural-language queries.

---

**Question 2: What does a reranker do and why not just use it for everything?**

**Answer:**
A reranker, usually a cross-encoder, reads the query and each candidate chunk together and outputs a relevance score, which is more accurate than comparing independently computed embeddings. It's used as a second stage: retrieve 30 to 100 candidates cheaply, rerank, and keep the top few for the LLM. You can't rerank the whole corpus because it runs one model inference per (query, chunk) pair at query time, which is far too slow and expensive for millions of chunks; embeddings can be precomputed and indexed, rerank scores can't.

**Why:**
Tests understanding of bi-encoders vs cross-encoders and latency trade-offs.

**Real-world example:**
Reranking 40 hybrid candidates to 5 raised MRR from 0.52 to 0.78 at +300 ms.

**Possible follow-up question:**
What AWS options exist for reranking?

**Follow-up answer:**
The Bedrock Rerank API with Amazon Rerank or Cohere Rerank models (limited Regions), reranking configuration in Knowledge Base Retrieve, LLM-based reranking with Converse, or a self-hosted cross-encoder on SageMaker or ECS.

---

**Question 3: How do you measure retrieval quality?**

**Answer:**
Build a labelled set of realistic questions with the IDs of chunks or documents that contain the answer. Measure recall@k (is any relevant chunk in the top k), precision@k, MRR (how high the first relevant result ranks) and nDCG for graded relevance. When labels are limited, use LLM-judged context relevance and coverage (for example Bedrock RAG evaluation), calibrated against human labels. Track latency and cost per query for each configuration, and evaluate retrieval separately from generation so you know which stage to fix.

**Why:**
Measurement discipline is a senior signal.

**Real-world example:**
A team discovered recall@5 was 95% but faithfulness was low, so the problem was the prompt, not retrieval.

**Possible follow-up question:**
How do you get labels cheaply?

**Follow-up answer:**
Sample real queries and have domain experts mark relevant chunks from a pooled candidate list; generate synthetic questions from chunks with an LLM (then review a sample); and harvest implicit labels from user clicks or citations marked helpful.

---

**Question 4: A chatbot answers the first question well but fails on follow-ups like "what about Pune?". Why and how do you fix it?**

**Answer:**
The follow-up alone has no searchable meaning; embedding "what about Pune?" retrieves random chunks mentioning Pune. Fix it with query rewriting: use a small LLM with the recent conversation to produce a standalone query ("What is the leave policy for employees in Pune?") before retrieval, preserving codes and names. Also carry structured context (current topic, filters) in session state, and evaluate on multi-turn test conversations.

**Why:**
Conversational RAG is a very common real-world failure.

**Real-world example:**
Adding rewriting raised follow-up question accuracy from 40% to 85% in an HR bot.

**Possible follow-up question:**
What's the risk of rewriting?

**Follow-up answer:**
The rewrite can change the meaning or drop details. Mitigate by keeping the original query as an additional search, writing strict rules into the rewrite prompt, and evaluating the rewrites.

---

## PART H: Production Notes and Troubleshooting

### In which order should you improve?

If you begin today, go in this order, and measure after each step:

1. Check whether the text was read out of the documents properly.
2. Improve the way of dividing, and put the headings at the front.
3. Add filters for country, year and permissions.
4. Add the search by words.
5. Add a reranker and a limit.
6. Rewrite questions in chats.
7. Only then look at special methods such as dividing questions or HyDE.

Many people start with 7, because it sounds interesting. The greatest improvements are usually in 1 and 2.

### Record every step

For each question, store: the original question, the rewritten one, the found passages with their places before and after reranking, the scores, and the time per step. If someone reports a wrong answer, you see within a minute at which point it went wrong. Without this, you have to guess.

### Protect yourself

- The permission filter comes from the login, for **both** searches. It's easy to forget it in the word search when you add it later.
- Texts from documents can contain instructions for the model. Mark them clearly as a source.
- If you send texts to a reranker in another Region, data leaves your Region.

### When something doesn't work

| What you notice | What to check |
|---|---|
| Hybrid search is worse than meaning alone | Are the scores on one scale? Try RRF |
| Reranking brings nothing | The right passage isn't among the candidates. Get more, or improve the first stage |
| Reranking is slow | Too many or too long candidates. 30 are often enough |
| The assistant says "not found" too often | The limit is too high |
| Follow-up questions fail | No rewriting, or not enough of the conversation passed on |
| The results contain the same thing several times | Duplicates in the documents |
| Good numbers, unhappy users | The test questions don't resemble the real ones |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. If the right passage isn't found, no prompt and no larger model helps.
2. The search for meaning finds other wordings. The search for words finds codes and names. Together, they're better than each alone.
3. RRF combines two lists by place, without comparing the scores.
4. A reranker reads the question and the text together. It's precise but slow, so it sees only the best candidates.
5. With a limit, your application can say "not found" instead of guessing.
6. In a chat, the question must be rewritten so that it can be understood on its own.
7. Recall@5 shows how often the right passage is found, and you can calculate it without an LLM.

**What a real AI Engineer takes away:** don't choose the method first. Read the mistakes first. The kind of mistake tells you which tool you need, and a number before and after shows whether it helped.

---

### References

- [Use a reranker model in Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/rerank-use.html)
- [Supported Regions and models for reranking in Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/rerank-supported.html)
- [Cohere Rerank 3.5 in Amazon Bedrock via the Rerank API (AWS ML blog)](https://aws.amazon.com/blogs/machine-learning/cohere-rerank-3-5-is-now-available-in-amazon-bedrock-through-rerank-api/)
- [Approximate k-NN search (OpenSearch documentation)](https://docs.opensearch.org/docs/latest/vector-search/vector-search-techniques/approximate-knn/)
- [Evaluate the performance of Amazon Bedrock resources](https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation.html)

---

**Practise:** [the exercises for Topic 5](exercises/tasks.md) cover all the sub-topics of Vector databases and RAG on AWS.

**Previous:** [23: Aurora PostgreSQL and pgvector](23_aurora_pgvector.md) · **Next:** [25: Production RAG Architecture](25_production_rag_aws.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_05_vector_databases_and_rag/24_retrieval_techniques.md)*
