# 17: Amazon Titan Embeddings

**[Topic 4: Amazon Bedrock](../README.md#topic-4-amazon-bedrock)** · **Sub-topic 17 of 42** · [All topics](../README.md) · [Exercises for Topic 4](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [16: Bedrock Model Access and APIs: Converse API and InvokeModel API](16_bedrock_apis.md) · **Next:** [18: Bedrock Knowledge Bases](18_bedrock_knowledge_bases.md)

---

## PART A: Topic Overview

### What an embedding is, explained from scratch

An employee asks your HR chatbot: "How do I carry forward my days off?" In the policy document, it says: "Unused annual leave may be transferred to the following year." Both mean the same. But compare the words: they have almost none in common. A normal text search finds nothing.

You need a way to compare **meaning** instead of letters. That's exactly what an **embedding** does.

An embedding model reads a text and returns a long list of numbers, for example 1,024 of them. This list describes what the text is about. It has one important property: **texts with a similar meaning get similar numbers.** The two sentences above would lie close together. A sentence about the canteen menu would be far away.

```python
embed("How do I carry forward my days off?")        # [0.021, -0.043, 0.008, ...]
embed("Unused annual leave may be transferred ...")  # [0.019, -0.040, 0.011, ...]  similar
embed("The server is restarted on Sunday.")          # [-0.052, 0.017, 0.064, ...]  different
```

The numbers above are invented to show the idea. You never have to read them, and none of them has a simple meaning such as "this is about holidays". You only compare them with each other. A computer can do this very quickly.

### What Titan is

**Amazon Titan Text Embeddings V2** is such a model. It comes from Amazon and is available in Bedrock. It isn't a chat model: you can't ask it anything. You put text in, and get numbers out. It's fast and very cheap compared with an LLM.

There are others in Bedrock, for example from Cohere, and Amazon's newer **Nova Multimodal Embeddings**, which can also handle images, audio and video. Titan is a good model to learn with, because its interface is simple.

### Why this is the heart of every RAG system

An LLM can't read 400 PDF files for every question. It would be too slow and too expensive, and they wouldn't fit in. So you have to find the five passages that belong to the question **first**. The LLM then reads only these.

Finding them is the job of embeddings. And here's a sentence that you should remember for your whole career: **if the right passage isn't found, even the best LLM can't give the right answer.** Beginners spend days improving the prompt although the problem is in the search.

### What else you can do with it

Once you can compare meaning, many tasks become simple:

- **Find duplicates.** Does this support ticket already exist in other words?
- **Sort.** Which of our ten departments does this e-mail fit best?
- **Group.** What are the most frequent topics in 5,000 customer comments?
- **Save money.** Has someone already asked this question? Then use the saved answer.

For all of these, you don't need an LLM, only a comparison of numbers.

### Where embeddings are weak

They understand meaning but not exact characters. For the search "error E-4012", an embedding may return passages about other errors, because they mean something similar. For item numbers, names and codes, the classic keyword search is better. Good systems therefore use both together. This is called hybrid search ([sub-topic 24](../topic_05_vector_databases_and_rag/24_retrieval_techniques.md)).

---

## PART B: Important Concepts, Explained One at a Time

### 1. A vector and its dimensions

The list of numbers is called a **vector**. The number of entries is called **dimensions**. With Titan V2, you can choose between 1,024, 512 and 256.

What does this mean? You can imagine that with more numbers, the meaning can be described more precisely. Think of a photo with many pixels and one with few: both show the same thing, but the larger one has more detail.

More dimensions also need more space and make the search somewhat slower. One vector with 1,024 numbers needs about 4 KB. With one million text passages, that's about 4 GB. With 256 dimensions, it's only 1 GB.

Which should you take? Begin with 1,024. Only when you have many millions of passages is it worth testing whether 512 or 256 are good enough. You can't switch easily: for this, you have to calculate all vectors again.

### 2. How similar are two vectors?

The usual measure is **cosine similarity**. It gives a number: close to 1 means "almost the same meaning", and close to 0 means "nothing in common".

You don't have to know the formula by heart, but it's short enough to show:

```python
import numpy as np

def cosine_similarity(a, b):
    a, b = np.array(a), np.array(b)
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
```

There are also the **dot product** and the **Euclidean distance**. The latter measures how far apart two points are, so here a **small** value is good. This is a common cause of mistakes: with some databases, a high number means "similar", with others a low one. Always look it up.

**Don't look for a universal threshold.** "From 0.8, it's a match" may be right for one model and completely wrong for another. The values depend on the model and your texts. Look at real examples, and decide on this basis.

### 3. Normalising: a small setting with a large effect

When calling Titan, you can write `"normalize": true`. All vectors then get the same length of 1. The meaning remains the same. The advantage is that the comparison becomes simpler and faster, and cosine and dot product return the same result.

Always set it to `true`, both for the documents and the questions. In this way, a whole class of mistakes doesn't even arise.

### 4. The most important rule: the same model everywhere

Vectors from two different models can't be compared. It's as if two people used coordinates from two different city maps. The numbers look similar, but they mean something else.

The unpleasant thing is that you **don't get an error message**. If both models return 1,024 numbers, the database compares them without complaint. The results are simply random.

So the documents and the question must be processed with exactly the same model, the same number of dimensions and the same settings. Store the name of the model with each vector. When someone asks in a year which model was used, you have the answer.

It follows that **changing the model means calculating everything again.** You build a second index next to the old one, fill it, compare the results, and only then switch over.

```text
documents with model A   ->  [0.2, 0.8, ...]  \
                                                 can be compared
question with model A    ->  [0.3, 0.7, ...]  /

question with model B    ->  [0.9, 0.1, ...]     another map: the numbers mean something else,
                                                 no error message, only bad results
```

**How to read this diagram**

Each line is a text that has been turned into numbers.

1. **Lines 1 and 2:** the documents and the question were converted by the **same** model, A. So their numbers are on the same map. `[0.2, 0.8]` and `[0.3, 0.7]` lie close together, and that really means that the texts are similar.
2. **Line 3:** the question was converted by model B. It also returns a list of numbers, but its map is a different one. The first number may mean "about leave" in A and "about technology" in B.

The database doesn't notice this. It compares the numbers and returns results. They're simply random. That's why this mistake is so unpleasant: no error, only bad answers.

**Remember:** when you change the embedding model, convert **all** the documents again, and not only the questions.

### 5. Chunks: why you don't embed whole documents

Titan can accept up to 8,192 tokens, which is about 6,000 words. So why not simply give it the entire document?

Because one vector can describe only **one** meaning. If a document of 20 pages deals with holidays, sick leave, travel costs and working from home, the vector becomes an average of everything. It fits every question a little and none really well.

So you divide the document into smaller pieces, called **chunks**, and create an embedding for each. The question about holidays then finds exactly the paragraph about holidays.

How large should a chunk be? Think about it from the reader's point of view: if you read **only this piece**, can you understand it? A single sentence like "This also applies in the second year" isn't understandable. A whole chapter contains too much. 300 to 800 tokens are a good starting value, that is, one to three paragraphs.

### 6. How to divide

**By fixed size.** Every 500 tokens, you cut. That's simple, but it may cut in the middle of a sentence. So you let the pieces **overlap** by, for example, 10 percent. What's at the edge appears in both.

**By structure.** You cut at headings and paragraphs. The author has already thought about what belongs together. For guidelines and manuals, this is usually the best way.

**By meaning.** A program recognises where the topic changes. This costs more computing time.

**Small for searching, large for reading.** You search with small, precise pieces, but give the LLM the entire section to which they belong. This often combines the advantages of both.

Here's a tip that helps immediately: put the title of the document and the heading at the beginning of each chunk. "Travel policy India > Hotel costs: The maximum amount is ..." is much easier to find than just "The maximum amount is ...".

Tables need special care. If you cut one in the middle, the lower half no longer has a header, and nobody knows what the numbers mean.

### 7. The request and the answer

With Titan V2, you use InvokeModel and send four fields at most:

- `inputText`: the text. It must not be empty.
- `dimensions`: 1024, 512 or 256.
- `normalize`: `true`.
- `embeddingTypes`: only if you want something special (see [section 8](#8-binary-vectors-when-the-numbers-become-huge)).

You get back the vector in `embedding`, and in `inputTextTokenCount` the number of tokens you pay for. There's no temperature, because nothing is invented here. The same text always gives practically the same vector.

One call processes **one** text. For 10,000 chunks, you make 10,000 calls. So you need a loop that does several at the same time and waits when you're too fast.

### 8. Binary vectors: when the numbers become huge

With hundreds of millions of vectors, storage becomes a real problem. Titan can also return **binary** vectors. Each number is then only 0 or 1. Instead of 4 KB, a vector needs only 128 bytes.

Some precision is lost. That's why it's usually done in two steps: with the binary vectors, you quickly find 200 candidates, and then sort these more precisely. For your first projects, you don't need this. It's good to know that it exists.

```text
normal vector     1,024 numbers x 32 bits   =   4 KB
binary vector     1,024 numbers x  1 bit    =   128 bytes

all vectors  -- binary, very fast -->  200 candidates  -- exact, only for these -->  the best 5
```

**How to read this diagram**

The upper part shows the size of a single vector, and the last line shows how it's used in a search.

1. **Normal:** 1,024 numbers with 32 bits each make 4 KB per vector. With 100 million vectors, that's 400 GB.
2. **Binary:** only one bit is stored for each number, "positive or negative". That's 128 bytes, a 32nd of it, so about 13 GB.
3. **The search has two steps:** first, all the vectors are compared with the small version. This is very fast but a little imprecise, so you take 200 candidates. Then only these 200 are compared exactly, and the best 5 remain.

It's like searching through applications: a quick look at all of them, and then a careful look at the few that fit.

You don't need this for your first projects. It becomes interesting when the memory for the vectors gets expensive.

### 9. How the search stays fast

With 1,000 vectors, you can compare the question with each one. With ten million, that would take too long for each question.

Vector databases therefore use a special index that looks only in promising areas. This is called **approximate search**, or ANN. "Approximate" means that it finds almost always, but not always, the very best matches. In return, it needs milliseconds instead of seconds. [22: OpenSearch](../topic_05_vector_databases_and_rag/22_opensearch_vector_engine.md) and [23: Aurora and pgvector](../topic_05_vector_databases_and_rag/23_aurora_pgvector.md) explain how it works.

### 10. Loading large amounts

When you process 500,000 chunks for the first time, you'll reach the limits of Bedrock. There are two ways to deal with this. Either you process them slowly with a queue and wait when necessary. Or you use **batch inference**: you put all texts into a file in S3, and get all vectors back in a file. That's cheaper and simpler, if you aren't in a hurry.

And afterwards, don't calculate anything twice. Create a **hash** for each chunk, a kind of fingerprint of the text. At the next run, compare it. If it's the same, the text hasn't changed, and you skip it. If only 200 of 500,000 chunks have changed, you pay for 200.

### 11. Languages, images and special fields

Titan V2 is optimised for English and supports many other languages, but not all equally well. If your employees ask in Hindi and the documents are in English, test this with real questions. Models specialised in several languages, for example from Cohere, may be better here.

The same applies to specialised language. In medicine or law, a general model may not see the difference between two terms that's obvious to an expert. The answer isn't to guess but to compare two models with 50 real questions.

If you also want to search images, you need a **multimodal** model. It puts texts and images into the same space, so that the text "red shoe" finds the photo of a red shoe.

### 12. Costs and confidentiality

Creating embeddings is cheap. An entire collection of company documents often costs less than a few dollars. More expensive are the database in which they're stored, and the repeated recalculation if nobody uses hashes.

And another point that many overlook: a vector looks like meaningless numbers, but it isn't anonymous. Researchers have shown that a part of the original text can be reconstructed from it. In addition, the text is usually stored next to it. So treat a vector database with the same care as the documents themselves.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official AWS page for each one is linked underneath it.

### Diagram 1: Preparing once, asking often

```mermaid
flowchart LR
    subgraph I["Preparation: once per document"]
        D["Document"] --> C["Divide into chunks"] --> E1["Titan: text to numbers"] --> V["Vector store"]
    end
    subgraph Q["For each question"]
        F["Question"] --> E2["Titan: the same model"] --> S["Find the most<br/>similar vectors"]
        S --> L["LLM writes the answer<br/>from the 5 best chunks"]
    end
    V --> S
```

**How to read this diagram**

There are two boxes: one happens in advance, the other with each question.

**Preparation (once per document):**

1. The document is divided into chunks.
2. Titan turns each chunk into a list of numbers.
3. The numbers are stored in the vector store.

**For each question:**

4. Titan turns the question into numbers too.
5. The vector store looks for the chunks whose numbers are the most similar. The arrow from the upper box shows where they come from.
6. The LLM gets the 5 best chunks and writes the answer.

Titan appears twice, and both times it must be the same model with the same settings.

Look at the time as well. The upper part takes minutes or hours but happens only once. The lower one happens with each question and only takes a fraction of a second up to the search.

Official reference: [Amazon Titan Text Embeddings models](https://docs.aws.amazon.com/bedrock/latest/userguide/titan-embedding-models.html)

### Diagram 2: Similar meaning lies close together

```mermaid
flowchart TB
    subgraph A["about access"]
        a1["reset my password"]
        a2["forgot my login"]
        a3["can't sign in"]
    end
    subgraph B["about payments"]
        b1["refund my payment"]
        b2["charged twice"]
    end
    Q["Question: I'm locked out of my account"] -->|"very close"| a3
    Q -->|"close"| a2
    Q -.->|"far away"| b1
```

**How to read this diagram**

Imagine a map on which every sentence has a place. Sentences with a similar meaning are close to each other.

1. On the map, there are two groups: sentences about access, and sentences about payments.
2. Now a question comes: "I'm locked out of my account." It gets a place on the map too.
3. The solid arrows show its neighbours: "can't sign in" is very close, "forgot my login" is close.
4. The dotted arrow shows "refund my payment". It's far away.

Notice that the word "locked" doesn't appear in any of the other sentences. A search for words would have found nothing. Still, the question lands in the right group, because the meaning is compared and not the letters.

In reality, there aren't two dimensions as on paper but 1,024. The idea is the same.

Official reference: [Nova Multimodal Embeddings model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-amazon-nova-multimodal-embeddings.html)

---

## PART D: AI Engineering Use Case

### The business problem

An HR department receives 2,000 questions a month. Almost all of them are already answered in 400 policy documents. It wants a search that understands the question, no matter how it's worded. And because many people ask the same thing, it doesn't want to pay for the same answer hundreds of times.

### The design

```mermaid
flowchart TB
    U["New PDF in S3"] --> L["Lambda: read, divide,<br/>compare fingerprint"]
    L -->|"only new or changed"| T["Titan"]
    T --> VS["Vector store: chunks"]
    Q["Question"] --> T2["Titan"]
    T2 --> C{"Has something very similar<br/>already been answered?"}
    C -->|"yes"| R["Return the saved answer"]
    C -->|"no"| S["Search for chunks"]
    VS --> S
    S --> LLM["LLM answers"]
    LLM --> R2["Return the answer<br/>and save it"]
```

**How to read this diagram**

There are two ways that come from above, one for documents and one for questions.

**A new PDF (left):** the function reads and divides it. It compares a fingerprint of each chunk with the stored one. Only what's new or changed goes to Titan. If one sentence has changed in a document with 200 chunks, you pay for one chunk and not for 200.

**A question (right):**

1. Titan turns the question into numbers.
2. **The diamond:** has something very similar already been answered? "How many days of leave?" and "How much leave do I get?" lie nearly at the same place. If yes, the saved answer is returned. No search, no LLM.
3. If no, everything runs normally: search for chunks, the LLM answers, and the answer is saved for next time.

So embeddings are used for two things here: to find passages, and to recognise a question that has been asked before. For the second, choose a strict limit, because "leave in India" and "leave in Germany" are also similar, but the answer is different.

### Building it, decision by decision

**First: how are the PDFs divided?** The team opens ten of them and really looks at them. They're clearly structured, with headings and short sections. So they're cut at the headings. If a section is longer than 800 tokens, it's divided further. The title and heading are placed at the beginning of each chunk.

**Second: which settings?** 1,024 dimensions, normalised. 400 documents result in about 12,000 chunks. That's about 50 MB of vectors. Saving here would make no sense.

**Third: what's stored in addition to the vector?** The text itself, the document, the section, the **country** and the name of the model. The country is important. Holiday rules in India and Germany are different, but the texts are very similar in meaning. Without a filter by country, the search would mix them up. The meaning alone isn't always enough.

**Fourth: how do they avoid paying twice?** With a **semantic cache**. For each question, they first check whether a very similar one was already answered. If so, the saved answer is returned without calling the LLM.

**Fifth: how similar is "very similar"?** This is the most difficult decision. "How many days of leave do I have?" and "How many days of sick leave do I have?" are very similar in the eyes of the model but have different answers. The team collects 100 pairs of questions, looks at the values and chooses a strict limit. It's better to call the LLM once too often than to give a wrong answer.

### How do they know that it works?

Before going live, they collect 60 real questions and note which section contains the answer. Then they measure: how often is the right section among the first five results? At first, it's 71 percent. After adding the headings to the chunks, it's 86. After adding keyword search for the policy numbers, it's 93. Such numbers are only an example. But this **way of working**, changing one thing and measuring again, is exactly what distinguishes an AI Engineer from someone who tries things out.

### What can go wrong

**A policy is changed, but the cache still returns the old answer.** That's why each saved answer notes which documents it came from. If one changes, the answers belonging to it are deleted.

**A PDF consists only of scanned images.** No text can be read, and the chunk is empty. First, you need text recognition, for example with Amazon Textract. Check when reading whether enough text came out, and report documents without text.

---

## PART E: Integration with AI Engineering Technologies

### boto3: embed and compare

```python
import json, math
import boto3

rt = boto3.Session(profile_name="learn").client("bedrock-runtime", region_name="ap-south-1")
EMBED_ID = "amazon.titan-embed-text-v2:0"

def embed(text: str, dims: int = 1024) -> list[float]:
    body = {"inputText": text, "dimensions": dims, "normalize": True}
    r = rt.invoke_model(modelId=EMBED_ID, body=json.dumps(body),
                        contentType="application/json", accept="application/json")
    return json.loads(r["body"].read())["embedding"]

def cosine(a, b):
    # vectors are normalised, so the dot product is the cosine similarity
    return sum(x * y for x, y in zip(a, b))

q = embed("I'm locked out of my account")
for s in ["How do I reset my password?", "I was charged twice", "Can't sign in to the portal"]:
    print(f"{cosine(q, embed(s)):.3f}  {s}")
```

### Chunk-and-embed helper with hashing

```python
import hashlib

def chunk_words(text: str, size: int = 350, overlap: int = 40) -> list[str]:
    words = text.split()
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, max(len(words) - overlap, 1), step)]

def chunk_records(doc_id: str, text: str, seen_hashes: set[str]) -> list[dict]:
    records = []
    for i, chunk in enumerate(chunk_words(text)):
        h = hashlib.sha256(chunk.encode()).hexdigest()
        if h in seen_hashes:          # unchanged chunk: skip re-embedding
            continue
        records.append({"id": f"{doc_id}#{i}", "doc_id": doc_id, "text": chunk, "hash": h,
                        "vector": embed(chunk), "model_id": EMBED_ID, "dims": 1024})
    return records
```

(Word count is a rough stand-in for tokens. For production use a tokenizer or structure-aware splitter.)

### FastAPI semantic search endpoint (in-memory demo)

```python
from fastapi import FastAPI
app = FastAPI()
DOCS = ["Employees get 24 days of paid leave.", "Laptops are replaced every 3 years.",
        "Expense claims must be filed within 30 days."]
VECS = [embed(d) for d in DOCS]          # done once at startup

@app.get("/search")
def search(q: str, k: int = 2):
    qv = embed(q)
    scored = sorted(zip(DOCS, (cosine(qv, v) for v in VECS)), key=lambda x: -x[1])
    return [{"text": t, "score": round(s, 3)} for t, s in scored[:k]]
```

Use a real vector store instead of a Python list beyond a few thousand chunks.

### LangChain

```python
from langchain_aws import BedrockEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore

emb = BedrockEmbeddings(model_id=EMBED_ID, region_name="ap-south-1",
                        model_kwargs={"dimensions": 512, "normalize": True})
store = InMemoryVectorStore.from_texts(DOCS, embedding=emb)
print(store.similarity_search("how many holidays do I get?", k=1))
```

Swap `InMemoryVectorStore` for `OpenSearchVectorSearch` or `PGVector` in later topics.

### LangGraph

A retrieval node embeds the question and queries the vector store; a grading node decides whether results are relevant enough or the query should be rewritten (corrective RAG), all using the same `BedrockEmbeddings` instance.

### Vector databases

Configure the index dimension (for example 1,024) and metric (cosine/inner product) to match the model. Store `model_id` and `dims` in metadata so you can detect mixed vectors.

### Docker / compute

Embedding calls need only boto3 and an IAM role. Bulk ingestion: Lambda fan-out from SQS, ECS tasks, or Bedrock batch inference for millions of chunks.

---

## PART F: Practical Implementation

> **Cost:** embedding a few hundred sentences costs a fraction of a rupee. Nothing persists unless you create a vector store (not in this lab).

### 1. Prerequisites

[16: Bedrock APIs](16_bedrock_apis.md) setup; Titan Text Embeddings V2 available in your Region (check the model catalog; if not in `ap-south-1`, use a Region where it is, and note that in your config).

### 2. Console

Open the **Model catalog**, search for "Titan Text Embeddings V2", and open its card. There you'll find the model ID, the dimensions, the Regions and the price. The chat playground doesn't apply to embeddings; use code.

### 3. CLI

```powershell
aws bedrock-runtime invoke-model --profile learn --region ap-south-1 `
  --model-id amazon.titan-embed-text-v2:0 `
  --body '{\"inputText\":\"What is RAG?\",\"dimensions\":256,\"normalize\":true}' `
  --cli-binary-format raw-in-base64-out emb.json
Get-Content emb.json | ConvertFrom-Json | Select-Object inputTextTokenCount
```

### 4. Project structure

```
embeddings-lab/
├── embed.py          # embed(), cosine()
├── chunking.py       # chunk_words(), hashing
├── compare_dims.py   # same queries at 256/512/1024, compare rankings
├── search_api.py     # FastAPI /search
└── data/policies.txt
```

### 5. Experiment: does dimension matter for your data?

1. Write 20 short policy sentences and 10 questions with the known correct sentence.
2. Embed everything at 256, 512 and 1,024 dims.
3. For each question, check if the correct sentence is the top-1 and in the top-3 (hit rate).
4. Compare hit rates and storage. This is a miniature retrieval evaluation, the habit you'll use in [24: Hybrid search and reranking](../topic_05_vector_databases_and_rag/24_retrieval_techniques.md) and [25: Production RAG](../topic_05_vector_databases_and_rag/25_production_rag_aws.md).

### 6. IAM

```json
{"Effect": "Allow", "Action": "bedrock:InvokeModel",
 "Resource": "arn:aws:bedrock:ap-south-1::foundation-model/amazon.titan-embed-text-v2:0"}
```

### 7. Network

Same `bedrock-runtime` endpoint as chat models; VPC interface endpoint for private workloads.

### 8. Security

Embeddings are derived from your data and can leak information (approximate text can sometimes be reconstructed), so protect vector stores like the source data: encryption, access control, per-tenant filtering. Don't embed secrets.

### 9. Common errors

| Error | Cause | Fix |
|---|---|---|
| `ValidationException: Malformed input request` | Wrong field names (for example `text` instead of `inputText`) | Use the documented body |
| `ValidationException` on empty input | Empty string | Skip empty chunks |
| `ValidationException` on too-long input | > 8,192 tokens / 50,000 chars | Chunk first |
| Dimension mismatch in vector DB | Index 1,536, model 1,024 | Recreate index with correct dimension |
| `ThrottlingException` | RPM quota during bulk loads | Backoff, lower concurrency, batch inference |
| Poor results | Mixed models/dims, no normalisation, bad chunking | Re-embed consistently; evaluate |

### 10. Debugging

Print vector length and the norm (should be ~1.0 when normalised). Inspect top-k results for test questions. Check `inputTextTokenCount` to understand cost.

### 11. Cost

Embed once; hash to skip unchanged chunks; choose dims based on evaluation; use batch inference for big backfills.

### 12. Cleanup

Delete `emb.json`. Nothing else was created.

### Development vs production

| Dev | Prod |
|---|---|
| Python list + cosine | Vector DB with ANN index |
| Re-embed on every run | Hash-based incremental ingestion |
| Fixed-size chunks | Structure-aware chunking, evaluated |
| No metadata | `doc_id`, section, version, ACL tags, `model_id`, `dims` |

---

## PART G: Interview Preparation

**Question 1: What is an embedding and how is it used in RAG?**

**Answer:**
An embedding is a fixed-length numeric vector that captures the semantic meaning of content, so similar meanings produce nearby vectors. In RAG, documents are split into chunks, each chunk is embedded and stored in a vector database with its text and metadata. At query time the question is embedded with the same model, the vector database returns the nearest chunks by cosine similarity (or dot product), and those chunks are passed to the LLM as context to generate a grounded answer with citations.

**Why:**
It's the foundation of every retrieval system.

**Real-world example:**
An HR assistant embedding 400 policy PDFs with Titan V2 and retrieving the top 5 chunks for each employee question.

**Possible follow-up question:**
Why not just use keyword search?

**Follow-up answer:**
Keyword search misses synonyms and paraphrases ("leave" vs "holiday"), while embeddings capture meaning. But embeddings can miss exact matches like product codes or error IDs, so production systems often use hybrid search combining BM25 and vectors, then rerank.

---

**Question 2: How do you choose the embedding dimension, and what happens if you change it later?**

**Answer:**
Higher dimensions usually give better retrieval quality but cost more storage, memory and search latency. Titan V2 supports 1,024, 512 and 256. I'd run a retrieval evaluation on a labelled set of questions (hit rate, recall@k, MRR) at each dimension and pick the smallest that meets the quality bar given corpus size. Changing dimension (or model) later means re-embedding the entire corpus and rebuilding the index, because vectors from different models or dimensions aren't comparable.

**Why:**
It's a real cost/quality trade-off and a migration risk.

**Real-world example:**
A team with 50 million chunks chose 512 dims after evaluation showed a 1% recall drop but half the storage and faster queries.

**Possible follow-up question:**
How would you migrate to a new embedding model with zero downtime?

**Follow-up answer:**
Build a new index in parallel, re-embed everything into it (batch inference), dual-write new documents to both, evaluate the new index offline and with shadow traffic, then switch reads via config, and delete the old index after a rollback window.

---

**Question 3: Your RAG system retrieves irrelevant chunks. How do you debug embedding-related causes?**

**Answer:**
First confirm consistency: the same model, dimensions and normalisation for documents and queries, and the vector index metric matches (cosine/inner product for normalised vectors). Check chunking: chunks too large dilute meaning, too small lose context, and splitting tables or headings breaks coherence. Inspect retrieved chunks for test questions, and build an evaluation set to measure recall@k. Check language mismatch (query language vs document language). Add metadata filters to narrow the search, try hybrid search for exact terms, and add a reranker. Finally compare embedding models on your data.

**Why:**
Retrieval quality usually limits RAG quality more than the LLM.

**Real-world example:**
A team found half their index used an old model's vectors after a partial migration; re-embedding fixed precision.

**Possible follow-up question:**
What's a reranker?

**Follow-up answer:**
A cross-encoder model (for example Cohere Rerank or Amazon Rerank on Bedrock) that scores the query and a chunk together as a pair. You retrieve, say, 50 candidates by vectors and rerank to the best 5, improving precision at modest cost. Covered in [24: Hybrid search and reranking](../topic_05_vector_databases_and_rag/24_retrieval_techniques.md).

---

**Question 4: What is a semantic cache and what are its risks?**

**Answer:**
A semantic cache stores previous question embeddings and their answers. When a new question's embedding is very close to a cached one (above a similarity threshold), you return the cached answer instead of calling the LLM, cutting cost and latency. Risks: returning a wrong answer when two questions are similar but differ in a key detail (dates, product names, user-specific data), serving stale answers after source documents change, and leaking one user's personalised answer to another. Mitigate with conservative thresholds, caching only non-personalised answers, scoping cache entries by tenant and document version, and TTLs.

**Why:**
It's a common cost optimisation question.

**Real-world example:**
An internal IT helpdesk bot served 35% of questions from cache with a 0.93 threshold and per-department cache scopes.

**Possible follow-up question:**
How do you choose the threshold?

**Follow-up answer:**
Label pairs of questions as "same answer" or "different answer", compute similarity distributions for both, and pick a threshold that keeps false matches very low; monitor user feedback after launch.

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

**Build a small test before you optimise anything.** 50 questions with the right source are enough at the beginning. Without them, every change is a feeling.

**Store the origin with each chunk:** document, section, date, permissions and model. You'll need all of this later for filtering, showing sources and cleaning up.

**Make it possible to run the process again.** Use fixed IDs, for example from the document, version and number of the chunk. If the process stops in the middle, you start it again, and nothing is duplicated.

**Delete too.** When a document is removed, its chunks must also disappear from the index. This is often forgotten, and then the chatbot quotes rules that no longer exist.

### Permissions belong in the search

If not everyone may read all documents, this must be considered **while searching**. Store with each chunk who may see it, and filter by it. The value for the filter comes from the login. Don't let the LLM decide: once a text is in the prompt, it can also appear in the answer.

### If the search finds the wrong things

Go through it in this order:

1. **Print the chunks** that were found and read them. Surprisingly many people never do this.
2. **Is the right text in the index at all?** Was the document read, and is the text complete?
3. **Is the chunk understandable on its own?** If not, change the way you divide.
4. **Are model, dimensions and normalisation the same** on both sides?
5. **Is it about a code, a name or a number?** Then you need keyword search in addition.
6. **Is the filter right?** A filter that's too strict removes the right result.

### Other situations

| What you notice | The most likely reason |
|---|---|
| `ValidationException` when embedding | Empty text or more than 8,192 tokens |
| The database rejects the vector | The number of dimensions is different from the one in the index |
| All results have nearly the same score | The same header or footer is in every chunk. Remove it |
| Good in English, weak in Hindi | Test a model for several languages |
| `ThrottlingException` while loading | Too many calls at once. Slow down or use batch |
| Results became random after an update | Someone changed the model without calculating the documents again |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. An embedding turns text into numbers so that a similar meaning gives similar numbers.
2. In RAG, it finds the right passages. If the search is wrong, the LLM can't save it.
3. Documents and questions need the same model, the same dimensions and the same settings. If not, you get no error, only bad results.
4. You divide documents, because one vector can describe only one topic well. Each piece must be understandable on its own.
5. Embeddings are weak with codes and names. Keyword search helps there.
6. With a fingerprint of the text, you calculate only what has changed.
7. A change of model means calculating everything again, in a second index next to the old one.

**What a real AI Engineer takes away:** if a RAG system gives bad answers, first read the passages that were found. In most cases, you'll see the problem there, and it's in the dividing or in the search, not in the prompt.

---

### References

- [Amazon Titan Text Embeddings models](https://docs.aws.amazon.com/bedrock/latest/userguide/titan-embedding-models.html)
- [Amazon Nova Multimodal Embeddings model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-amazon-nova-multimodal-embeddings.html)
- [Batch inference](https://docs.aws.amazon.com/bedrock/latest/userguide/batch-inference.html)
- [Inference using the Invoke API](https://docs.aws.amazon.com/bedrock/latest/userguide/inference-api.html)

---

**Practise:** [the exercises for Topic 4](exercises/tasks.md) cover all the sub-topics of Amazon Bedrock.

**Previous:** [16: Bedrock Model Access and APIs: Converse API and InvokeModel API](16_bedrock_apis.md) · **Next:** [18: Bedrock Knowledge Bases](18_bedrock_knowledge_bases.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_04_bedrock/17_bedrock_embeddings.md)*
