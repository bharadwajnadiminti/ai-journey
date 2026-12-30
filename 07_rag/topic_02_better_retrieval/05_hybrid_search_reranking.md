# 5: Hybrid search and reranking

**[Topic 2: Better retrieval](../README.md#topic-2-better-retrieval)** · **Sub-topic 5 of 11** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [4: Vector databases](../topic_01_retrieval_basics/04_vector_databases.md) · **Next:** [6: Query rewriting](06_query_transformation.md)

---

## Overview

Searching by meaning finds "vacation" when the text says "leave". But it fails with order numbers, error codes and names. Searching by words is exactly the other way round. **Hybrid search** does both and combines the results. After that, a **reranker** looks at the best candidates more closely and puts them in the right order. For most RAG systems, these two steps are the most rewarding improvement.

**After this sub-topic you can**

- explain BM25 and write it yourself
- combine two lists of results with reciprocal rank fusion
- use a reranker, and say why it's better than embeddings
- set the number of candidates and passages with reasons
- measure what each step brings

**Why an AI Engineer needs it:** the language model can only answer from what's in the prompt. These steps decide whether the right passage is there, and whether it stands among 5 or among 50.

## 1. Two kinds of search, two kinds of mistakes

| Question | By meaning (vectors) | By words (full text) |
|---|---|---|
| "How many vacation days do I get?" (text says "leave") | Finds it | Doesn't |
| "What does error E1042 mean?" | Finds any error | Finds exactly this one |
| "Contact for Meera Krishnan" | Finds other contacts | Finds it |
| "The app is terribly slow" (text: "performance problems") | Finds it | Doesn't |

They complement each other. So: both.

## 2. BM25: searching by words

BM25 has been the standard for full-text search for decades. It rates a document by three ideas:

- **How often** does the word appear in it? Ten times isn't ten times as good as once. The effect levels off.
- **How rare** is the word overall? "E1042" says a lot, and "the" says nothing.
- **How long** is the document? A hit in a short text weighs more than in a long one.

```python
import math
import re
from collections import Counter

DOCS = {
    "d1": "Every employee gets 24 days of paid leave per year.",
    "d2": "Error E1042 means that the license has expired. Renew it in the portal.",
    "d3": "Error E2001 means that the network can't be reached.",
    "d4": "Unused leave expires on 31 March of the next year.",
    "d5": "The portal shows all licenses of your department.",
}

def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())

class BM25:
    def __init__(self, docs: dict[str, str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.counts = {d: Counter(words(t)) for d, t in docs.items()}
        self.lengths = {d: sum(c.values()) for d, c in self.counts.items()}
        self.average = sum(self.lengths.values()) / len(docs)
        appears_in = Counter(w for c in self.counts.values() for w in c)
        self.rarity = {w: math.log(1 + (len(docs) - n + 0.5) / (n + 0.5)) for w, n in appears_in.items()}

    def search(self, query: str, k: int = 3) -> list[tuple[str, float]]:
        scores = {}
        for d, counts in self.counts.items():
            norm = self.k1 * (1 - self.b + self.b * self.lengths[d] / self.average)
            score = sum(self.rarity[w] * counts[w] * (self.k1 + 1) / (counts[w] + norm) for w in words(query) if w in counts)
            if score > 0:
                scores[d] = round(score, 2)
        return sorted(scores.items(), key=lambda x: -x[1])[:k]

bm25 = BM25(DOCS)
print(bm25.search("What does error E1042 mean?"))      # [('d2', 2.01), ('d3', 0.88)]
print(bm25.search("How many vacation days?"))          # [('d1', 1.4)]
print(bm25.search("vacation"))                         # []
```

`E1042` pulls d2 clearly to the top, because it's rare. For "vacation", there's nothing: this word is in no document.

In practice, you don't write this yourself. OpenSearch and Elasticsearch use BM25, PostgreSQL has its own full-text search ([JSONB and pgvector](../../04_sql_and_data/topic_02_postgres_for_applications/07_jsonb_and_pgvector.md)), and for small quantities, there's the package `rank-bm25`. Good full-text searches also reduce words to their stem ("licenses" and "license"), which is missing here.

## 3. Combining: reciprocal rank fusion

BM25 delivers 2.01, and the vector search 0.71. These numbers can't be compared. The simple solution: use only the **rank**. This is called **reciprocal rank fusion (RRF)**:

```python
def rrf(*rankings: list[str], k: int = 60) -> list[tuple[str, float]]:
    scores = Counter()
    for ranking in rankings:
        for position, doc in enumerate(ranking, start=1):
            scores[doc] += 1 / (k + position)
    return [(d, round(s, 4)) for d, s in scores.most_common()]

by_words = ["d2", "d3", "d5"]
by_meaning = ["d3", "d2", "d1"]
print(rrf(by_words, by_meaning))
# [('d2', 0.0325), ('d3', 0.0325), ('d5', 0.0159), ('d1', 0.0159)]
```

Whoever is near the top in both lists wins. The 60 is a common value that prevents first place from dominating everything. RRF needs no tuning, and that's why it's so popular. With enough test questions, you can also weight one of the two lists more strongly.

```mermaid
flowchart LR
    Q["Question"] --> A["Vector search<br/>top 50"]
    Q --> B["BM25<br/>top 50"]
    A --> F["RRF<br/>top 50"]
    B --> F
    F --> R["Reranker"]
    R --> P["top 5<br/>into the prompt"]
```

**How to read this diagram**

A question goes to two searches at the same time. Read it from left to right.

1. **The vector search** finds texts with a similar meaning, even if other words are used.
2. **BM25** finds exact words. That's its strength with names, error numbers and abbreviations such as "E-4711".
3. **RRF** combines both lists. It doesn't look at the scores, because they can't be compared with each other. It looks at the **places**: whoever is far up in both lists comes first.
4. **The reranker** reads the 50 best again and puts them in a better order.
5. **The top 5** go into the prompt.

From left to right, there are fewer and fewer passages, and each step looks more closely. The beginning is fast and rough, and the end is slow and precise.

Run both searches at the same time, and use the same filters for both. A forgotten filter for access rights in the second search is a data leak.

## 4. Reranking

The vector search has a weakness by design: question and document are turned into numbers **separately**. The document vector was calculated long before anybody knew the question. So details of the question can't play a role.

A **reranker** (also **cross-encoder**) reads the question and the passage **together** and gives one number for how well they fit. That's much more exact and much slower. You can't do it for a million documents, but you can for 50.

| | Embedding (bi-encoder) | Reranker (cross-encoder) |
|---|---|---|
| Reads | Each separately | Both together |
| Calculated beforehand | Yes | No |
| Suitable for | Millions | 20 to 200 |
| Understands "without", "only", "not for interns" | Hardly | Considerably better |

A small stand-in, to see the effect. It rewards passages in which the words of the question are close together and penalises exceptions that nobody asked for:

```python
def toy_reranker(question: str, passage: str) -> float:
    q, p = set(words(question)), words(passage)
    overlap = len(q & set(p)) / len(q)
    penalty = 0.4 if "interns" in p and "interns" not in q else 0
    return round(overlap - penalty, 2)

CANDIDATES = {
    "a": "Interns get 12 days of leave per year.",
    "b": "The year begins in January.",
    "c": "Employees get 24 days of leave per year.",
}
question = "How many days of leave do employees get per year?"
print(sorted(((toy_reranker(question, t), d) for d, t in CANDIDATES.items()), reverse=True))
# [(0.7, 'c'), (0.2, 'a'), (0.1, 'b')]
```

For real, it looks like this:

```python
from sentence_transformers import CrossEncoder

reranker = CrossEncoder("BAAI/bge-reranker-v2-m3")          # open, multilingual
scores = reranker.predict([(question, text) for text in CANDIDATES.values()])
```

As a service, there are rerankers from Cohere, Voyage and others, also through Amazon Bedrock. They typically cost 1 to 2 dollars per 1,000 searches and take 100 to 300 milliseconds.

You can also have a language model rate the passages. That's flexible, but slower and more expensive than a specialised reranker.

```mermaid
flowchart LR
    subgraph S["search: separately and fast"]
        Q1["question"] --> V1["vector"]
        D1["document"] --> V2["vector"]
        V1 --> C["compare"]
        V2 --> C
    end
    subgraph R["reranker: together and slower"]
        QD["question + document"] --> M["model reads both"] --> P["score"]
    end
    C -->|"only the best 50"| QD
```

**How to read this diagram**

The upper box is the search, and the lower one is the reranker. The difference is **when** the question and the document meet.

1. **In the search, each one becomes a vector separately.** The vector of the document was calculated last week, when nobody knew the question yet. So only two finished vectors are compared. That's extremely fast, even with 100,000 documents.
2. **In the reranker, the model reads both together.** It can see that the question asks about interns, and that the document only talks about employees. That's more precise, but it has to be calculated anew for every pair.

If you let the reranker read all 100,000, a question would take minutes. That's why there's the arrow at the end: **only the best 50** from the search get there.

## 5. A score as a limit

The numbers of a reranker say more than cosine values: they measure whether the passage **answers** the question. So they're suitable for a limit: "if no passage is above 0.3, the answer is: I can't find anything about this."

```python
def select(scored: list[tuple[str, float]], limit: float, at_most: int) -> list[str]:
    return [d for d, s in sorted(scored, key=lambda x: -x[1]) if s >= limit][:at_most]

print(select([("c", 0.92), ("a", 0.35), ("b", 0.02)], limit=0.3, at_most=5))     # ['c', 'a']
print(select([("x", 0.08), ("y", 0.03)], limit=0.3, at_most=5))                  # []
```

Determine the limit with your test set, including questions that **don't** have an answer in the documents.

## 6. How many?

- **Candidates** from the search: 50 to 100. Here, only one thing matters: is the right one among them?
- **Passages in the prompt**: 3 to 8. More cost more, and can distract the model.

Also pay attention to **variety**. If five of five passages come from nearly identical versions of the same document, four places are wasted. Limit the number per document:

```python
def at_most_per_document(ranked: list[dict], per_document: int, total: int) -> list[str]:
    used, result = Counter(), []
    for chunk in ranked:
        if used[chunk["doc"]] < per_document:
            used[chunk["doc"]] += 1
            result.append(chunk["id"])
    return result[:total]

ranked = [{"id": "7#1", "doc": 7}, {"id": "7#2", "doc": 7}, {"id": "7#3", "doc": 7}, {"id": "9#4", "doc": 9}]
print(at_most_per_document(ranked, per_document=2, total=3))       # ['7#1', '7#2', '9#4']
```

A related method is called **MMR** (maximal marginal relevance). It chooses the next passage so that it fits and at the same time brings something new.

**A funnel:** at the beginning, nothing may be missing. At the end, nothing unnecessary may be left.

```mermaid
flowchart LR
    A["100,000 chunks"] -->|"vectors and words"| B["50 to 100 candidates"] -->|"reranker"| C["3 to 8 passages"] --> D["prompt"]
```

**How to read this diagram**

This is a funnel. Look at how the number gets smaller at each station.

1. **100,000 chunks** are searched with vectors and words.
2. **50 to 100 candidates** are left. Here, it's about not **missing** anything. If the right passage isn't among them, nobody can bring it back later.
3. **3 to 8 passages** remain after the reranker. Here, it's about leaving out everything unnecessary.
4. **They go into the prompt.**

So the two numbers have different tasks. If the right passage is often missing in the candidates, increase the first one. If it's there but the answer is still wrong, there are often too many passages in the prompt, and you reduce the second one.

## 7. Measuring each step

Add one step at a time, and measure separately:

| Step | Recall@50 | Recall@5 | Time |
|---|---|---|---|
| Vectors only | 0.84 | 0.66 | 40 ms |
| BM25 only | 0.71 | 0.58 | 15 ms |
| Hybrid (RRF) | 0.95 | 0.77 | 45 ms |
| Hybrid + reranker | 0.95 | 0.90 | 230 ms |

How to read this table:

- **Recall@50** says whether the search finds it at all. A reranker can't change this number. What isn't among the 50, it can't move up.
- **Recall@5** says whether it ends up in the prompt. This is where the reranker works.

If recall@50 is low, work on the search and the chunks. If recall@50 is high and recall@5 is low, you need a reranker. With this one distinction, you avoid most of the detours.

## How an AI Engineer uses this

The IT support of a company uses an assistant. Users complain: "It never finds my error code." You look at 100 questions from the log and sort them:

- 35 contain a code, a name of a system or a ticket number.
- 50 are descriptions in everyday language.
- 15 can't be answered with the documents.

The search used only vectors. For the first group, the recall@5 was 0.31, and for the second, 0.82. The average of 0.66 had hidden this.

You add BM25 with RRF: the first group rises to 0.94, and the second stays. The reranker brings 0.88 for the second. And for the 15 without an answer, the limit of the reranker makes sure that the assistant says "I can't find anything about this", instead of explaining a similar error.

The whole change: two days, no new model, no new database, because PostgreSQL could already do both.

## Common mistakes

- Only vectors, although users search for codes and names.
- Adding up the scores of two searches directly.
- A filter in only one of the two searches.
- Passing only 5 candidates to the reranker. It can hardly change anything then.
- Looking only at the average instead of at groups of questions.
- 20 passages in the prompt "to be safe".

## Interview questions with answers

**Question 1: Why hybrid search?**

**Answer:** Vector search finds the same meaning in other words, but it's weak with exact terms such as product numbers, names and codes. BM25 is strong exactly there, but doesn't know synonyms. I run both at the same time and combine the lists with reciprocal rank fusion, because the scores aren't comparable, but the ranks are.

**Why it matters:** In company documents, there are many terms of their own. Vector search alone is one of the most common causes of bad RAG systems.

**Real example:** For spare parts, the recall@5 rose from 0.4 to 0.95, because users search for part numbers.

**Follow-up:** When is BM25 alone enough? **Answer:** If users search with the same words as in the documents, such as lawyers looking for paragraphs or developers looking for function names. It's fast, cheap and easy to explain. It's always worth having as a comparison.

---

**Question 2: What's the difference between an embedding model and a reranker?**

**Answer:** The embedding model turns question and document into vectors separately. That's why the documents can be calculated beforehand and millions searched. The reranker reads both together and is therefore more exact, but has to be run for each pair. So I use embeddings and BM25 to get 50 candidates, and the reranker to choose the best 5.

**Why it matters:** This two-stage principle, first broad and cheap, then narrow and exact, is found in every large search engine.

**Real example:** The question "leave rules for interns" brought the general rules first. The reranker moved the passage about interns to first place.

**Follow-up:** What do you do if the reranker is too slow? **Answer:** Fewer candidates, a smaller model, shorter passages, or a GPU. And I check whether it brings enough at all to be worth the time.

### More questions, short answers

1. **What's the 60 in RRF?** A damping value, so that the first places don't dominate too strongly.
2. **Which three ideas are in BM25?** Frequency with saturation, rarity of the word, and length of the document.
3. **Which number does a reranker improve?** Recall@5, not recall@50.
4. **What's MMR?** A choice that takes both relevance and variety into account.

## Quick revision

```text
vectors top 50 + BM25 top 50 -> RRF -> reranker -> limit -> top 5
```

- Meaning and words complement each other.
- Combine ranks, not scores.
- Reranker: question and passage together, for few candidates.
- Recall@50 checks the search, recall@5 the ranking.
- A limit makes "not found" possible.

## Quick self-check

1. Recall@50 is 0.60. Will a reranker help?
2. Why can't you simply add 2.01 (BM25) and 0.71 (cosine)?
3. Users type exact part numbers. Which search do you start with?

<details>
<summary>Answers</summary>

1. Hardly. For 40 percent of the questions, the right passage isn't among the candidates. First improve the search, the chunks, or the question.
2. They have different scales. BM25 has no upper limit, and the larger numbers would dominate.
3. A full-text search with BM25. Add vectors for descriptions in everyday language.

</details>

## Resources

- [Elastic: practical BM25](https://www.elastic.co/blog/practical-bm25-part-2-the-bm25-algorithm-and-its-variables): the formula explained
- [Sentence Transformers: retrieve and rerank](https://sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html): with code
- [The RRF paper](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf): two pages, easy to read

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Better retrieval.

**Previous:** [4: Vector databases](../topic_01_retrieval_basics/04_vector_databases.md) · **Next:** [6: Query rewriting](06_query_transformation.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2007_rag/topic_02_better_retrieval/05_hybrid_search_reranking.md)*
