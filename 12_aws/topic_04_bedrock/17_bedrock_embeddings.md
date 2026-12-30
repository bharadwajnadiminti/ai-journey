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

### embed.py: turn texts into vectors and compare them

```python
"""embed.py: turns texts into vectors and compares them"""
import json
import os

import boto3

MODEL_ID = "amazon.titan-embed-text-v2:0"
client = boto3.client("bedrock-runtime", region_name=os.getenv("AWS_REGION", "ap-south-1"))


def embed(text: str, dimensions: int = 1024) -> list[float]:
    body = {"inputText": text, "dimensions": dimensions, "normalize": True}
    response = client.invoke_model(
        modelId=MODEL_ID,
        body=json.dumps(body),
        contentType="application/json",
        accept="application/json",
    )
    return json.loads(response["body"].read())["embedding"]


def similarity(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))      # enough, because the vectors are normalised


if __name__ == "__main__":
    question = embed("I'm locked out of my account")
    for text in ["How do I reset my password?", "I was charged twice", "Can't sign in to the portal"]:
        print(f"{similarity(question, embed(text)):.3f}  {text}")
```

The function `similarity` is shorter than the formula from [Part B, section 2](#2-how-similar-are-two-vectors). Because of `"normalize": True`, all vectors have the length 1, so there's nothing left to divide by. Each number of the first vector is multiplied by the number at the same place in the second one, and everything is added up. This is the **dot product**.

When you run the file, the sentence about signing in to the portal should get the highest value, followed by the one about the password. The one about the money should be clearly lower. Notice that "locked out" and "can't sign in" don't have a single word in common. A keyword search would've found nothing.

### chunking.py: divide a document, and skip what you already know

```python
"""chunking.py: divides a text and embeds only what's new"""
import hashlib
from pathlib import Path

from embed import MODEL_ID, embed


def chunk_words(text: str, size: int = 350, overlap: int = 40) -> list[str]:
    words = text.split()
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, max(len(words) - overlap, 1), step)]


def records_for(doc_id: str, text: str, known: set[str]) -> list[dict]:
    records = []
    for number, chunk in enumerate(chunk_words(text)):
        fingerprint = hashlib.sha256(chunk.encode()).hexdigest()
        if fingerprint in known:                 # this text hasn't changed
            continue
        records.append({
            "id": f"{doc_id}#{number}",
            "doc_id": doc_id,
            "text": chunk,
            "hash": fingerprint,
            "vector": embed(chunk),
            "model_id": MODEL_ID,
            "dimensions": 1024,
        })
    return records


if __name__ == "__main__":
    text = Path("data/policies.txt").read_text(encoding="utf-8")
    known: set[str] = set()
    for run in (1, 2):
        new = records_for("policies", text, known)
        known.update(record["hash"] for record in new)
        print(f"run {run}: {len(new)} chunks embedded")
```

`chunk_words` cuts after 350 words each. The next piece begins only 310 words later, so the last 40 words of one piece also stand at the beginning of the next one. That's the overlap from Part B, section 6. Counting words is only a rough replacement for counting tokens. For real documents, a method that follows headings and paragraphs is better ([Chunking](../../07_rag/topic_01_retrieval_basics/03_chunking.md)).

`hashlib.sha256` calculates the fingerprint. The same text always gives the same one, and a single changed letter gives a completely different one. In the second run of the example, nothing is new, so the program doesn't call Bedrock a single time. In a real system, the known fingerprints aren't in a variable but in the database next to the vectors.

Also look at what's stored with each vector: where the text comes from, and with which model and how many dimensions the vector was made. You'll need this on the day when you change the model.

### search_api.py: a search by meaning as an API

```python
"""search_api.py: a small search by meaning"""
from fastapi import FastAPI

from embed import embed, similarity

DOCUMENTS = [
    "Employees get 24 days of paid leave per year.",
    "Laptops are replaced every three years.",
    "Expense claims must be handed in within 30 days.",
]
VECTORS = [embed(document) for document in DOCUMENTS]      # only once, at the start

app = FastAPI()


@app.get("/search")
def search(q: str, k: int = 2) -> list[dict]:
    question = embed(q)
    scores = [(similarity(question, vector), text) for vector, text in zip(VECTORS, DOCUMENTS)]
    best = sorted(scores, reverse=True)[:k]
    return [{"score": round(score, 3), "text": text} for score, text in best]
```

These 20 lines contain the whole idea of a vector database: prepare the vectors of the documents once, turn only the question into a vector for each request, and return the nearest ones. The difference is only the size. This program compares the question with **every** document. With a few thousand sections, that's still fast enough. With a million, you need the index of a real vector database.

### LangChain: the same in five lines

```python
from langchain_aws import BedrockEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore

embeddings = BedrockEmbeddings(
    model_id="amazon.titan-embed-text-v2:0",
    region_name="ap-south-1",
    model_kwargs={"dimensions": 512, "normalize": True},
)
store = InMemoryVectorStore.from_texts(
    ["Employees get 24 days of paid leave per year.", "Laptops are replaced every three years."],
    embedding=embeddings,
)
print(store.similarity_search("How many holidays do I get?", k=1)[0].page_content)
```

`InMemoryVectorStore` keeps the vectors only in memory. When the program ends, they're gone. This is ideal for trying things out. Later, you replace this one class with the one for your database. The rest of your program stays as it is, because all vector stores in LangChain have the same functions. How this looks for OpenSearch and PostgreSQL is shown in [sub-topic 22](../topic_05_vector_databases_and_rag/22_opensearch_vector_engine.md) and [sub-topic 23](../topic_05_vector_databases_and_rag/23_aurora_pgvector.md).

### LangGraph: a search that checks itself

In a graph, the search becomes one node. It turns the question into a vector and fetches the passages. The next node can then check whether they're really useful. If not, a third node writes the question in other words, and the search starts again. This is called **corrective RAG**. It's important that all nodes use the same `embeddings` object. Then nobody can accidentally search with another model or with other dimensions.

### In a vector database

When you create the index, you have to state two things that must fit your model: the number of **dimensions**, for example 1,024, and the **measure** of similarity. For normalised vectors, take cosine or the inner product, which is another name for the dot product. Also store `model_id` and `dimensions` with each entry. Then a simple query shows you whether two kinds of vectors have been mixed up in your index.

### Containers and large amounts

Creating embeddings doesn't need a GPU on your side, only boto3 and a role. For a few thousand sections, a loop is enough. For more, distribute the work: a queue in SQS with Lambda functions or ECS tasks behind it, or a batch job in Bedrock for millions of sections.

---

## PART F: Practical Implementation

> **Cost:** turning a few hundred sentences into vectors costs a fraction of a rupee. Since you don't create a database in this lab, nothing keeps running.

You'll create a vector with a command first, then run the three programs from Part E, and at the end do a small experiment that teaches you more about embeddings than any text.

### Step 1: What you need

You need the profile `learn` from [0: Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md) and a Region in which Titan Text Embeddings V2 is available. If you're not in Mumbai, look it up in the model catalog. If you have to take another Region, write it into the configuration of your project, because the documents and the questions must always go to the same model.

### Step 2: Look at the model in the console

Open the **Model catalog** in Bedrock, search for "Titan Text Embeddings V2" and open its page. You'll find the model ID, the possible numbers of dimensions, the Regions and the price per 1,000 or per million tokens there. Compare this price with the one of a chat model. You can't try out embeddings in the playground for chats, because the answer isn't a text.

### Step 3: One vector with a command

Create a file called `text.json`:

```json
{"inputText": "What is RAG?", "dimensions": 256, "normalize": true}
```

```shell
aws bedrock-runtime invoke-model --model-id amazon.titan-embed-text-v2:0 --body fileb://text.json vector.json --profile learn
python -c "import json; print(json.load(open('vector.json'))['inputTextTokenCount'])"
```

The first command writes the answer into the file `vector.json`. Open it once and look at the 256 numbers. The second command prints only the number of tokens that you've paid for.

### Step 4: Run the three programs

Create this folder with the files from Part E. As `policies.txt`, take any text of a few pages, for example the terms of an online shop:

```text
embeddings-lab/
├── embed.py
├── chunking.py
├── search_api.py
├── data/
│   └── policies.txt
└── requirements.txt     boto3[crt], fastapi and uvicorn, one per line
```

Tell your terminal which profile it should take:

**Windows (PowerShell):**

```powershell
$env:AWS_PROFILE = "learn"
```

**Mac and Linux:**

```bash
export AWS_PROFILE=learn
```

```shell
python embed.py
python chunking.py
uvicorn search_api:app
```

With the API running, open `http://127.0.0.1:8000/search?q=How many holidays do I have` in the browser. The sentence about paid leave should be at the top, although the word "holidays" isn't in it.

Then ask something that isn't in the documents, for example about the weather. You still get two results. This is an important lesson: a vector search **always** returns something, namely the nearest, even if it's far away. Look at the score. It's much lower. In a real system, you have to decide what happens then ([25: Production RAG](../topic_05_vector_databases_and_rag/25_production_rag_aws.md)).

### Step 5: An experiment: how many dimensions do you need?

1. Write down 20 short sentences with rules, as in `search_api.py`, and 10 questions. For each question, note which sentence is the right one.
2. Turn everything into vectors three times: with 256, 512 and 1,024 dimensions.
3. For each question, check whether the right sentence is in first place, and whether it's among the first three. The share of the questions for which this is true is called the **hit rate**.
4. Compare the three hit rates, and calculate how much memory each version needs.

This is a small evaluation of a search, and exactly what you'll do on a large scale in [24: Hybrid search and reranking](../topic_05_vector_databases_and_rag/24_retrieval_techniques.md) and in [25: Production RAG](../topic_05_vector_databases_and_rag/25_production_rag_aws.md). In exercise 2 of this topic, you do it with real data.

### Step 6: Which permissions does the application need?

Only a single one, and only for this model:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "bedrock:InvokeModel",
      "Resource": "arn:aws:bedrock:ap-south-1::foundation-model/amazon.titan-embed-text-v2:0"
    }
  ]
}
```

### Step 7: Network

Embeddings use the same address as the chat models. In a private subnet, you need the interface endpoint for `bedrock-runtime`.

### Step 8: The security rules that matter most

1. **Protect the vectors like the documents themselves.** From a vector, a part of the text can be reconstructed. So encrypt the database, limit the access, and filter by customer.
2. **Don't embed any secrets.** What's in the index can be found.
3. **Check who may see a section while you're searching,** and not only when the answer is finished.

### Step 9: Errors you'll probably meet

| What you see | What it means | What to do |
|---|---|---|
| `ValidationException`: malformed input request | A field has the wrong name, for example `text` instead of `inputText` | Compare it with the documentation of exactly this model |
| `ValidationException` with some sections | The text is empty | Skip empty sections |
| `ValidationException` with a long text | It has more than 8,192 tokens or 50,000 characters | Divide it first |
| The database refuses the vector | The index was created for another number of dimensions, for example 1,536 instead of 1,024 | Create the index again with the right number |
| `ThrottlingException` when loading a lot | Too many requests per minute | Fewer at the same time, longer pauses, or a batch job |
| The results are bad, but there's no error | Two models are mixed up, normalisation is missing, or the sections are badly divided | Calculate everything again in the same way, and measure |

### Step 10: How to find the cause

**Print the length of the list.** Is it really 1,024?

**Calculate the length of the vector**, so the root of the sum of all squares. For a normalised one, it's very close to 1.

**Read the five best results** for some test questions yourself. This is the most important check, and the one that's done least often.

**Look at `inputTextTokenCount`** if the costs surprise you.

### Step 11: What costs money

The embeddings themselves are cheap. It becomes expensive if you calculate everything again each night, although almost nothing has changed. So compare the fingerprints. Decide on the number of dimensions with a test, because it determines how much memory the database needs. And use a batch job for the first big load.

### Step 12: Clean-up

Delete `vector.json`. You haven't created anything in AWS.

### Development versus production

| While you're learning or developing | In production |
|---|---|
| A Python list and a loop over everything | A vector database with an index |
| Everything is calculated again with each run | Only what has changed, thanks to the fingerprints |
| Sections of a fixed size | Sections that follow the structure of the document, checked with a test |
| Only the text is stored | In addition the document, section, version, permissions, model and dimensions |

---

## PART G: Interview Preparation

**Question 1: What's an embedding, and what's its role in RAG?**

**Answer:**
An embedding is a list of numbers that describes the meaning of a text. Texts with a similar meaning get similar numbers, even if they use other words. In a RAG system, I divide the documents into sections, turn each one into such a list, and store it in a vector database together with the text and its origin. When a question comes, I turn it into numbers with the same model. The database returns the sections whose numbers are nearest, usually measured with cosine similarity. I then give these sections to the language model, and it writes an answer from them and names its sources.

**Why:**
Every search by meaning is based on this. If you can explain it in simple words, the interviewer knows that you've understood it and not only learnt it.

**Real-world example:**
An HR assistant has divided 400 guidelines into sections and turned them into vectors with Titan V2. For every question, it fetches the five nearest ones and answers from them.

**Possible follow-up question:**
Why isn't a normal keyword search enough?

**Follow-up answer:**
It only finds the words that are really there. Somebody who asks about "holidays" doesn't find a text about "paid leave". Embeddings do find it. But they have their weaknesses with codes, names and error numbers, because these hardly have a meaning. That's why many production systems do both, combine the results, and let a reranker sort them.

---

**Question 2: How do you choose the number of dimensions, and what happens if you want to change it later?**

**Answer:**
More dimensions usually mean slightly better results, but also more memory, higher costs and a slower search. Titan V2 offers 1,024, 512 and 256. I don't decide this by feeling. I take a set of questions with the right sections, measure for each version how often the right one is found, and choose the smallest that's good enough. With a small amount of data, I simply take 1,024. If I want to change it later, I have to turn all documents into vectors again and create a new index. The old and the new vectors can't be compared.

**Why:**
It's a decision that you can't easily change after a year. The interviewer wants to see that you test before you commit yourself.

**Real-world example:**
A team with 50 million sections took 512 dimensions. In the test, they lost one percent of the hits, but only needed half the memory, and the search was faster.

**Possible follow-up question:**
How do you change to a new embedding model without interrupting the service?

**Follow-up answer:**
I build a second index next to the old one. All documents are turned into vectors again with the new model, best with a batch job. During this time, new documents go into both. Then I compare both with my test questions, and let real questions run through the new one in the background without showing the results. If it's better, I switch over in the configuration. I keep the old index for some days, so that I can go back.

---

**Question 3: Your RAG system finds sections that don't fit. What do you check?**

**Answer:**
First, I read the sections that were found. That often shows the reason at once. Then I check the basics: were the documents and the questions processed with the same model, the same dimensions and the same normalisation, and does the measure in the index fit? After that, I look at the way the documents were divided. If a section is too large, its meaning gets blurred. If it's too small, or cut in the middle of a table, nobody can understand it. Then I check the languages: do the users ask in Hindi, while the documents are in English? If codes or names are important, I add a keyword search. I use filters to search only in the right area, and a reranker to sort the results. And all this with a set of test questions, so that I see whether a change really helps.

**Why:**
In most RAG systems, the search is the weak point and not the language model. Whoever begins with the prompt searches in the wrong place.

**Real-world example:**
A team changed the model, but the job stopped halfway. Half of the index still consisted of old vectors, and nobody saw an error. After everything had been calculated again, the search was good again.

**Possible follow-up question:**
What's a reranker?

**Follow-up answer:**
It's a model that reads the question and a section **together** and gives a score for how well they fit. That's more exact than comparing two separate vectors, but also slower. So I first fetch about 50 candidates with the vector search and let the reranker find the best five. On Bedrock, there are models from Cohere and Amazon for this. More about it in [24: Hybrid search and reranking](../topic_05_vector_databases_and_rag/24_retrieval_techniques.md).

---

**Question 4: What's a semantic cache, and what can go wrong with it?**

**Answer:**
A semantic cache remembers questions and their answers, and it finds them by meaning. When a new question arrives, I compare its vector with those of the earlier ones. If one is very similar, I return its answer and don't need the language model at all. This saves money and time. But it's risky. Two questions can be very similar and still need different answers, for example "What did we sell in 2025?" and "What did we sell in 2026?". An answer can be out of date because the document has changed. And in the worst case, one user gets the personal answer of another. So I set the threshold high, store only answers that are the same for everybody, keep the entries of different customers apart, let every entry expire after a fixed time, and delete it earlier if the document changes.

**Why:**
A popular question about saving costs. The interviewer listens to whether you also see the dangers.

**Real-world example:**
The assistant of an IT department answers a third of all questions from the cache. Each department has its own area in it, and questions about one's own account are never stored.

**Possible follow-up question:**
How do you find the right threshold?

**Follow-up answer:**
With examples. I collect pairs of questions and mark whether they need the same answer. Then I look at the similarity of both groups. I choose the value in such a way that wrong matches almost never occur, even if I use the cache less often because of it. A wrong answer costs more than a call to the model. After the launch, I watch the feedback of the users.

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
