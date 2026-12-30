# 2: Embeddings

**[Topic 1: Search with meaning](../README.md#topic-1-search-with-meaning)** · **Sub-topic 2 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [1: What RAG is and when to use it](01_rag_overview.md) · **Next:** [3: Loading and chunking documents](03_chunking.md)

---

## Overview

An embedding turns a text into a list of numbers so that texts with a similar meaning get similar numbers. With this, a computer can calculate how close "How do I reset my password?" is to "I can't get into my account", although the two share hardly any words. Embeddings are the basis for semantic search, for recommendations, for finding duplicates and for grouping texts.

**After this sub-topic you can**

- explain what a vector says, and what it doesn't
- calculate similarity
- create embeddings with an API or a local model
- choose a model by sensible criteria
- name the typical weaknesses

**Why an AI Engineer needs it:** in a RAG system, the embedding model decides what the language model gets to see. And it's the part that's hardest to exchange later: with a new model, all documents have to be embedded again.

## 1. The idea: meaning as a place

Imagine a map on which every text has a place. Texts about leave are close together, and texts about passwords are somewhere else. On a map, two numbers are enough for a place. For meaning, you need a lot more: typically 384 to 3,072. Each number stands for a property that the model has learned by itself. Nobody can say what number 217 means.

```python
import math

# invented, with 3 dimensions: [leave, technology, money]
TEXTS = {
    "How many vacation days do I get?": [0.95, 0.05, 0.10],
    "Annual leave is 24 days.": [0.90, 0.02, 0.15],
    "My laptop doesn't start.": [0.03, 0.98, 0.05],
    "Travel expenses are paid monthly.": [0.15, 0.03, 0.95],
}

def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))

question = TEXTS["How many vacation days do I get?"]
for text, vector in TEXTS.items():
    print(round(cosine(question, vector), 2), text)
```

```text
1.0 How many vacation days do I get?
1.0 Annual leave is 24 days.
0.09 My laptop doesn't start.
0.26 Travel expenses are paid monthly.
```

**Cosine similarity** measures the angle between two arrows: 1 means the same direction, 0 means nothing in common. The length of the arrows doesn't matter.

Many models deliver vectors with the length 1 (**normalised**). Then cosine similarity is simply the **dot product**: multiply and add up. That's faster, and the order is the same. The third common measure is the **Euclidean distance**. With normalised vectors, it gives the same order too. Use what the model's page recommends.

**The map, strongly simplified to two directions:**

```text
      ^
      |   "How do I reset my password?"
      |      "I can't log in"
      |
      |                                         "days of leave"
      |                                            "vacation for interns"
      |                                       "time off at Christmas"
      +-------------------------------------------------------------->

A question becomes a point too. The search returns the texts that are closest to it.
```

**How to read this diagram**

Each text is a point, and texts with a similar meaning lie close together.

1. **At the top left** are two sentences about logging in. They have no important word in common, but they mean nearly the same thing.
2. **At the bottom right** are three texts about free time from work: leave, vacation, time off.
3. **The question becomes a point too.** "How much holiday do I get?" would land at the bottom right, and the search returns the points closest to it.

In the picture there are two directions. A real embedding has several hundred to a few thousand, and nobody can draw this. But the idea is the same: a distance can be calculated in every case.

What the single directions mean, nobody knows exactly. The model has worked them out itself during training.

## 2. Creating embeddings

With an API:

```python
from openai import OpenAI

client = OpenAI()

def embed_all(texts: list[str], model: str = "text-embedding-3-small", batch: int = 100) -> list[list[float]]:
    vectors = []
    for start in range(0, len(texts), batch):
        response = client.embeddings.create(model=model, input=texts[start:start + batch])
        vectors += [item.embedding for item in response.data]
    return vectors

print(len(embed_all(["first text", "second text"])))       # 2
```

Send several texts in one request. 100 single requests take nearly 100 times as long.

Or locally, without a key and without costs:

```python
from sentence_transformers import SentenceTransformer       # uv add sentence-transformers

model = SentenceTransformer("BAAI/bge-m3")                  # downloaded once, about 2 GB
vectors = model.encode(["first text", "second text"], normalize_embeddings=True)
print(vectors.shape)                                        # (2, 1024)
```

Smaller ones such as `all-MiniLM-L6-v2` (about 90 MB, English) are enough for practising and run quickly on any laptop.

**Question and document can be treated differently.** Some models expect a prefix such as `query: ...` and `passage: ...`, and some APIs a parameter like `input_type="query"`. If you forget this, everything seems to work, but the search is noticeably worse. So read the page of the model.

## 3. Searching

Searching means: calculate the similarity to all vectors and take the best. With NumPy, that's one line and fast up to about 100,000 texts:

```python
import numpy as np

rng = np.random.default_rng(0)
documents = rng.normal(size=(50_000, 384)).astype(np.float32)
documents /= np.linalg.norm(documents, axis=1, keepdims=True)
query = documents[123] + rng.normal(scale=0.02, size=384)          # similar to document 123
query /= np.linalg.norm(query)

scores = documents @ query                                          # all similarities at once
best = np.argpartition(-scores, 5)[:5]
best = best[np.argsort(-scores[best])]
print(best[0], round(float(scores[best[0]]), 2), documents.nbytes // 1_000_000, "MB")     # 123 0.94 76 MB
```

You only need a database for this when there are more of them, or when you want to filter and update ([4: Vector databases](04_vector_databases.md)).

```mermaid
flowchart LR
    Q["question"] --> E["embedding model"] --> V["question vector"]
    V --> C["compare with<br/>all stored vectors"]
    D[("document vectors<br/>calculated beforehand,<br/>with the SAME model")] --> C
    C --> T["the best 5"]
```

**How to read this diagram**

There are two ways into the comparison: the question from the left, and the documents from below.

1. **The question** goes through the embedding model and becomes a vector.
2. **The documents** were turned into vectors beforehand and stored. That happens once and not with every question.
3. **The comparison** calculates how similar the question is to each stored vector.
4. **The best 5** are returned.

The words in capital letters are the most important ones: with **the same model**. Every model has its own arrangement of the points. If you calculate the documents with model A and the question with model B, you're comparing places on two different maps. There's no error message. The results are simply nonsense.

## 4. Which model?

| Criterion | What to look at |
|---|---|
| **Languages** | Do your documents contain Hindi, German or a mixture? Then a multilingual model |
| **Quality for your subject** | Only your own test decides |
| **Length** | Many cut off after 512 tokens, others take 8,000. Everything after that is ignored **silently** |
| **Dimensions** | More memory and slower search, with a small gain |
| **Privacy** | May the texts go to a provider? |
| **Price** | Usually very low: 1 million tokens cost a few cents |

Known ones in December 2026: from OpenAI `text-embedding-3-small` and `-large`, others from Cohere, Voyage and Google, Amazon Titan ([Amazon Titan Embeddings](../../12_aws/topic_04_bedrock/17_bedrock_embeddings.md)), and open ones such as BGE-M3, the E5 family and Qwen3-Embedding. The **MTEB** ranking on Hugging Face compares hundreds. Use it to choose three candidates, and then test with your own data:

```python
def recall_at_k(results: dict[str, list[str]], expected: dict[str, str], k: int) -> float:
    return sum(expected[q] in results[q][:k] for q in expected) / len(expected)

expected = {"q1": "hr-1", "q2": "it-4", "q3": "fin-2", "q4": "hr-9"}
model_a = {"q1": ["hr-1", "hr-2"], "q2": ["it-1", "it-4"], "q3": ["fin-2", "fin-1"], "q4": ["hr-2", "hr-3"]}
model_b = {"q1": ["hr-2", "hr-1"], "q2": ["it-4", "it-1"], "q3": ["fin-1", "fin-2"], "q4": ["hr-9", "hr-1"]}
for name, results in (("A", model_a), ("B", model_b)):
    print(name, recall_at_k(results, expected, 1), recall_at_k(results, expected, 2))
# A 0.5 0.75
# B 0.5 1.0
```

**Recall@k** is the share of questions for which the right chunk is among the first k. It's the most important number for a search. 30 to 50 questions are enough to rule out bad candidates.

## 5. Dimensions and memory

```python
def index_size_gb(chunks: int, dimensions: int, bytes_per_number: int = 4) -> float:
    return round(chunks * dimensions * bytes_per_number / 1e9, 1)

for dims in (384, 1024, 3072):
    print(dims, index_size_gb(5_000_000, dims), "GB")
# 384 7.7 GB
# 1024 20.5 GB
# 3072 61.4 GB
```

With five million chunks, this becomes noticeable, because the index should be in memory. Two tricks:

- **Shortening.** Some models are trained so that the first numbers are the most important (**Matryoshka** embeddings). You can cut 3,072 down to 1,024 and lose little. After that, normalise again.
- **Fewer bits.** Store each number as `int8` instead of `float32`, which is a quarter, or even as a single bit. Then fetch the best 100 roughly, and recalculate these exactly.

## 6. What embeddings can't do

This is the most important section, because it explains why semantic search alone is seldom enough:

- **Exact terms.** Order number `A-4711-B`, error code `E1042`, rare names: for the model, these are meaningless characters. A search for words is better here.
- **Negation.** "with alcohol" and "without alcohol" are close together.
- **Numbers.** "24 days" and "42 days" are nearly the same.
- **Similar isn't the same as useful.** For the question "What's the notice period?", another **question** about the notice period is more similar than the answer.
- **Long texts become vague.** One vector for ten pages is an average of everything, and close to nothing.
- **A score has no fixed meaning.** 0.8 can be excellent with one model and completely average with another. So you can't take a limit from an article. Determine it with your own data.

```python
def threshold_report(right: list[float], wrong: list[float]) -> None:
    for limit in (0.3, 0.4, 0.5):
        kept = sum(s >= limit for s in right) / len(right)
        noise = sum(s >= limit for s in wrong) / len(wrong)
        print(f"limit {limit}: keeps {kept:.0%} of the right ones and {noise:.0%} of the wrong ones")

threshold_report(right=[0.71, 0.55, 0.48, 0.62, 0.39], wrong=[0.44, 0.31, 0.28, 0.51, 0.35, 0.22])
```

```text
limit 0.3: keeps 100% of the right ones and 67% of the wrong ones
limit 0.4: keeps 80% of the right ones and 33% of the wrong ones
limit 0.5: keeps 60% of the right ones and 17% of the wrong ones
```

There's no limit that separates them cleanly. That's normal, and the reason why there's a second, more exact step afterwards ([5: Hybrid search and reranking](../topic_02_better_retrieval/05_hybrid_search_reranking.md)).

## 7. Changing the model

Vectors from two models can't be compared, not even if they have the same length. If you change the model, everything has to be embedded again. Without an outage, it works like this:

1. Fill a second index with the new model, while the old one is running.
2. New and changed documents go into both.
3. Compare both with your test questions.
4. Switch over with a setting. Keep the old index for a few days.

So store with every vector which model it came from. And keep the text, so that you can embed it again at any time.

```mermaid
flowchart LR
    A["index 1, old model<br/>answers all questions"] --> B["fill index 2<br/>with the new model"] --> C["compare both with<br/>your test questions"] --> D["switch over"] --> E["delete index 1<br/>after a few days"]
```

**How to read this diagram**

You want to change to a better embedding model. Your 200,000 stored vectors come from the old one, and the two don't fit together. Read from left to right how it works without a break.

1. **Index 1 keeps answering all the questions.** The users don't notice anything.
2. **Index 2 is filled in the background** with vectors from the new model.
3. **Compare both** with your test questions. Is the new one really better for **your** documents?
4. **Switch over.** In the code, that's only one setting.
5. **Delete index 1 after a few days,** and not immediately. If something goes wrong, you switch back within seconds.

The mistake would be to calculate only the new documents with the new model and to put them into the old index. Then two kinds of vectors are mixed in one index.

## 8. What else you can use them for

- **Duplicates**: two tickets with a similarity above a tested limit are probably the same problem.
- **Classification**: compare a text with the average vector of each category. Astonishingly good for ten lines of code.
- **Grouping**: which topics appear in 10,000 reviews? ([Clustering and dimension reduction](../../13_ml_and_deep_learning/topic_01_ml_foundations/05_unsupervised_learning.md))
- **Recommendations**: "similar articles".
- **Outliers**: questions that are far away from all your documents show what's missing in your knowledge base.

## How an AI Engineer uses this

An Indian company has documents in English and employees who ask questions in Hindi, English and a mixture ("mera leave balance kaise check karu"). You choose the model like this:

1. 60 questions: 20 in English, 20 in Hindi, 20 mixed, each with the right document.
2. Three candidates: a small English one, a multilingual open one, and one from an API.
3. Recall@5 **per language**:

| Model | English | Hindi | Mixed |
|---|---|---|---|
| Small, English | 0.90 | 0.15 | 0.40 |
| Multilingual, open | 0.90 | 0.85 | 0.75 |
| API | 0.95 | 0.90 | 0.80 |

The average of the first would have been 0.48, but the real insight is in the columns. The open one is nearly as good as the API and runs in-house. With this table, the decision takes five minutes.

## Common mistakes

- Embedding the question with a different model than the documents.
- Forgetting the prefix for question and document.
- Texts longer than the limit of the model. The rest is dropped without a warning.
- Taking a limit for similarity from a blog.
- Choosing the first place of a ranking without testing it.
- Not storing the original text.

## Interview questions with answers

**Question 1: What's an embedding, and how do you measure similarity?**

**Answer:** An embedding is a vector that represents the meaning of a text. The model was trained so that related texts are close together. I usually measure the similarity with the cosine of the angle. With normalised vectors, this is the dot product. The number itself has no absolute meaning. What matters is the order.

**Why it matters:** It's a basic question for RAG, and "no absolute meaning" shows practical experience.

**Real example:** A limit of 0.8 had been taken from a tutorial. With the model used, even perfect matches only had 0.6, and the assistant always answered "I can't find it".

**Follow-up:** Why cosine and not the distance? **Answer:** Cosine ignores the length of the vectors. With normalised ones, both give the same order. I take the measure for which the model was trained.

---

**Question 2: How do you choose an embedding model?**

**Answer:** By requirements first: languages, length of the chunks, privacy, cost. That leaves two or three. I test these with 30 to 50 real questions and measure recall@k, separately for languages and kinds of question. I also pay attention to the dimensions, because they determine the memory and speed, and to how easily I could change later.

**Why it matters:** Rankings measure general tasks. Your subject may look different.

**Real example:** For medical texts, a model from place 14 was better than the first, because it had seen more specialist language.

**Follow-up:** Can you train embeddings yourself? **Answer:** Yes, by fine-tuning with pairs of questions and fitting passages. A few thousand pairs can bring a clear improvement for a special subject. First I'd use up hybrid search and reranking.

### More questions, short answers

1. **Why should you embed in batches?** Fewer requests, many times faster.
2. **What happens with a text that's too long?** With most models, it's cut off silently.
3. **What are Matryoshka embeddings?** Vectors that you may shorten, because the most important information is at the beginning.
4. **Why are product numbers a problem?** They have no meaning that the model could have learned.

## Quick revision

- Similar meaning, close vectors. Cosine measures the angle.
- The same model, and the right prefix, for questions and documents.
- Weak with numbers, negations, codes and long texts.
- Compare candidates with recall@k on your own questions.
- Changing the model = embedding everything again.

## Quick self-check

1. Document embedded with model A, question with model B, both with 1,024 dimensions. Does it work?
2. Users search for error codes like "E1042" and find nothing. Why, and what helps?
3. How much memory do 1 million vectors with 1,536 dimensions need?

<details>
<summary>Answers</summary>

1. No. It gives numbers, but they mean nothing. Each model has its own map.
2. The code has no meaning for the model. An additional search for exact words helps.
3. 1,000,000 x 1,536 x 4 bytes = about 6.1 GB, plus the index structure.

</details>

## Resources

- [Sentence Transformers](https://sbert.net/): local models, with good examples
- [MTEB leaderboard](https://huggingface.co/spaces/mteb/leaderboard): comparison of models
- [OpenAI: embeddings](https://developers.openai.com/api/docs/guides/embeddings): with a parameter for shortening

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Search with meaning.

**Previous:** [1: What RAG is and when to use it](01_rag_overview.md) · **Next:** [3: Loading and chunking documents](03_chunking.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2007_rag/topic_01_retrieval_basics/02_embeddings.md)*
