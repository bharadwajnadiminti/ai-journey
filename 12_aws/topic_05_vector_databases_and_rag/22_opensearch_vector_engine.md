# 22: Amazon OpenSearch and Vector Engine

**[Topic 5: Vector databases and RAG on AWS](../README.md#topic-5-vector-databases-and-rag-on-aws)** · **Sub-topic 22 of 42** · [All topics](../README.md) · [Exercises for Topic 5](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [21: Model Evaluation and Fine-tuning](../topic_04_bedrock/21_model_evaluation_finetuning.md) · **Next:** [23: Aurora PostgreSQL and pgvector](23_aurora_pgvector.md)

---

## PART A: Topic Overview

### What OpenSearch is, explained from scratch

In [17: Embeddings](../topic_04_bedrock/17_bedrock_embeddings.md), you turned texts into vectors. Now you have a million of them, and with each question, you need the ten most similar ones, within a fraction of a second. You could compare the question with every single vector. With a million, this takes too long, and with 40 million, it's hopeless. You need a database that's built for it.

**OpenSearch** is a search engine. Companies have used it for years to search through products, logs and documents. You enter words, and it finds the texts in which they appear, sorted by how well they fit. It's open source and was created from Elasticsearch. **Amazon OpenSearch Service** is the version that AWS runs for you.

A few years ago, it learned something new: it can also store vectors and search for similar ones. So it can do two things in one system:

- **Search for words:** "Find texts with `E-4012`."
- **Search for meaning:** "Find texts that say something similar to this question."

And it can combine both in one request. That's the main reason why it's so popular for RAG.

### Why you need both kinds of search

Take a question from technical support: "What does error E-4012 mean when uploading?"

The search for meaning understands "problem when uploading" and finds many texts about upload problems. But E-4012 means nothing to it. It may put the page about E-4015 at the top, because it's worded similarly.

The word search finds exactly the page with `E-4012`. But if someone asks, "Why can't I send my file?", it finds nothing, because the document says "upload" and not "send".

Together, they cover both cases. This is called **hybrid search**. Real users ask both kinds of questions, often in the same sentence.

### Two ways to use it

**Managed clusters (domains).** You choose the number and size of the servers. You have full control, and you're responsible for choosing them sensibly. You pay for as long as they run.

**OpenSearch Serverless.** You only create a **collection** and don't think about servers. AWS adjusts the capacity automatically.

With Serverless, there's something you must know, or it will cost you money. There are two generations. **Classic**, the older one, always charges a minimum capacity, even if nobody searches. **NextGen**, the newer one and now the default on the console, can switch off its computing power after about ten minutes without use. You then pay only for storage. The first search after such a break takes 10 to 30 seconds longer.

Many tutorials on the internet still show Classic. If you follow one and forget to delete the collection, you'll see it on your bill.

### When something else is better

OpenSearch is powerful, but it's another system that you have to understand, secure and pay for. If you already have a PostgreSQL database and a few million vectors, pgvector is usually simpler ([sub-topic 23](23_aurora_pgvector.md)). If you have huge amounts of vectors but few questions, S3 Vectors is cheaper ([sub-topic 4](../topic_02_storage_compute_network/04_amazon_s3.md)). For a first test with 1,000 texts, the memory of your program is enough.

Take OpenSearch when you need word search and meaning together, with many filters, large amounts and many users.

---

## PART B: Important Concepts, Explained One at a Time

### 1. An index is like a table

If you come from the world of SQL, this comparison helps: an **index** in OpenSearch corresponds to a table. A **document** corresponds to a row. It's a JSON object with several fields.

In a RAG system, one document is usually **one chunk**, not a whole PDF:

```json
{
  "text": "Error E-4012 appears when the file is larger than 100 MB ...",
  "embedding": [0.021, -0.043, 0.008],
  "tenant_id": "acme",
  "doc_id": "upload-guide-v3",
  "updated": "2026-11-02"
}
```

(The vector is shortened here. In reality, it has 1,024 numbers.)

### 2. The mapping: what kind of field is it?

In a table, you say which type each column has. In OpenSearch, this is called a **mapping**. Three types are important for you:

- `text`: is broken down into words, so that you can search for single words in it.
- `keyword`: stays as it is. This is for things that you compare exactly, such as a customer ID.
- `knn_vector`: a vector.

```json
{
  "settings": {"index.knn": true},
  "mappings": {"properties": {
    "text":      {"type": "text"},
    "tenant_id": {"type": "keyword"},
    "doc_id":    {"type": "keyword"},
    "updated":   {"type": "date"},
    "embedding": {"type": "knn_vector", "dimension": 1024,
                  "method": {"name": "hnsw", "space_type": "cosinesimil", "engine": "faiss",
                             "parameters": {"m": 16, "ef_construction": 128}}}
  }}
}
```

The number `1024` must match your embedding model exactly. If your model returns 512 numbers, OpenSearch rejects the document.

A frequent mistake is to store `tenant_id` as `text`. It's then broken into parts, and the filter finds "acme-india" also when you search for "acme". For IDs, always use `keyword`.

The other settings under `method` are explained in the next two sections. On Serverless in the NextGen version, you can leave out `method` and write only `space_type`, because the service chooses the rest itself.

### 3. How it finds similar vectors so quickly: HNSW

You often hear this abbreviation in interviews. It stands for Hierarchical Navigable Small World. The idea is easier than the name.

Imagine a social network. You want to reach a person whom you don't know. You ask the friend who's closest to them. This friend asks one of their friends who's even closer. After a few steps, you've arrived, although you've spoken to only a tiny fraction of all people.

HNSW connects each vector with its most similar neighbours. The search begins at some point, looks at its neighbours, jumps to the one most similar to the question, and repeats this until no neighbour is better.

In order not to take thousands of small steps, there are several **levels**. At the top, there are only a few vectors with long connections. There, you quickly get to the right area. Below, there are more and more, and the search becomes more precise. In the lowest level, all vectors are present.

The result: instead of ten million comparisons, a few hundred or thousand are enough.

The price is that the search doesn't look everywhere. It might miss the very best match. That's why it's called **approximate** search. In practice, it finds, for example, 97 of the 100 best ones. For RAG, that's enough.

### 4. Three adjusting screws

**`m`**: how many neighbours each vector is connected to. More connections make the search more reliable but need more memory.

**`ef_construction`**: how carefully the connections are chosen when building. A higher value makes the index better and the building slower.

**`ef_search`**: how many candidates are looked at during a search. A higher value finds more and takes longer.

The first two are set when creating the index. You can change the third later. Begin with the default values. Only when you've **measured** that good results are missing, increase `ef_search`. NextGen sets these values itself, so you'll need this section mainly for managed clusters, and for interviews.

There's another procedure called **IVF**. It sorts vectors into groups and searches only the most promising ones. It needs less memory but must first be trained with data. HNSW is the usual choice.

### 5. A search for meaning

This is what a request looks like. You send the vector of the question and say how many results you want:

```json
{
  "size": 10,
  "query": {
    "knn": {
      "embedding": {
        "vector": [0.021, -0.043, 0.008],
        "k": 10,
        "filter": {"term": {"tenant_id": "acme"}}
      }
    }
  }
}
```

Look at where the `filter` is: **inside** the `knn` part. This is important, and the next section explains why.

### 6. Filtering: before or after?

You want the ten best results from the customer "acme". There are two ways, and one of them is a trap.

**Afterwards:** first, you look for the ten most similar vectors among **all** customers. Then you throw away those that don't belong to acme. Perhaps only one remains, or none at all. The user sees an empty result, although acme has good documents.

**During the search:** OpenSearch considers the filter while searching, and returns ten results that all belong to acme.

If you write the filter inside the `knn` part, the second happens. If you write it outside, you get the first. The mistake is mean, because it doesn't show up in small tests with one customer. It only appears in production with 800.

```text
afterwards           10 nearest of ALL customers    [ x x A x x x x x x x ]    then filter   ->  1 result
during the search    looks on, counts only acme     [ A A A A A A A A A A ]                  ->  10 results

A = belongs to acme      x = belongs to another customer
```

**How to read this diagram**

Each line shows the ten results that a search works with. `A` belongs to the customer acme, and `x` belongs to somebody else.

1. **Afterwards:** first, the ten most similar are searched for among all the customers. Only one of them belongs to acme. Then the filter throws away the other nine. The user sees one result, although acme perhaps has a hundred suitable documents.
2. **During the search:** the filter already applies while searching. Vectors that don't belong to acme aren't counted. The search goes on until ten from acme have been found.

You notice the mistake most with **small** customers. A large one has many documents, so there are always some among the first ten. A small one gets empty results, and nobody understands why.

**Remember:** in OpenSearch, write the filter **into** the `knn` part of the query, not next to it.

### 7. The word search: BM25

The classic search is sorted by a formula called **BM25**. You don't need to know the formula, but you should know the three ideas behind it:

- A text in which the word appears several times fits better. But ten times isn't ten times as good as once.
- **Rare** words count more. "E-4012" says a lot. "The" says nothing.
- In a short text, a match counts more than in a long one.

It works without a model, costs little, and you can explain why a result was found. Don't underestimate it.

### 8. Hybrid search: combining two lists

Both searches return a list with scores. How do you make one list out of them?

You can't simply add the scores. BM25 gives values such as 14.2 or 27.8. The vector search gives something between 0 and 1. The word search would always win.

There are two solutions:

**Normalising.** The scores in both lists are converted to the range from 0 to 1. Then you add them with weights, for example 30 percent words and 70 percent meaning. In OpenSearch, a **search pipeline** does this.

**Counting by rank.** You ignore the scores and look only at the place. Whoever is near the top in both lists wins. This is called **Reciprocal Rank Fusion (RRF)**. It needs hardly any adjusting and is a good starting point.

[24: Hybrid search and reranking](24_retrieval_techniques.md) goes into this in more detail.

### 9. The memory: why vectors become expensive

For a fast search, the HNSW network should be in the main memory. Let's calculate how large it is. Rule of thumb for each vector: 1.1 × (4 × dimensions + 8 × m) bytes.

With 1,024 dimensions and m = 16, that's about 4.6 KB. With 10 million vectors, it's about 46 GB. And for safety, you want a second copy, so 92 GB. Servers with this much memory cost several hundred dollars a month or more.

You can reduce it by storing the numbers less precisely (**quantisation**): with half precision, half is enough, and with one byte per number, a quarter. The results become slightly worse. You can also use fewer dimensions or keep a part on disk.

With Serverless, you don't have to calculate this yourself. NextGen makes the vectors 32 times smaller by default, and it loads only the parts that a search really needs into the memory. But you pay for what's used there, too, so fewer dimensions are still worth a test.

### 10. Who may access it?

With **Serverless**, three things must be right, and beginners almost always forget one:

- **Network policy:** from where may the collection be reached, from the internet or only through a private endpoint?
- **Data access policy:** which IAM role may read or write which index? This is a separate rule **in OpenSearch**.
- **IAM policy:** the role additionally needs `aoss:APIAccessAll`.

So even an administrator gets a `403` if they aren't named in the data access policy.

Another trap: requests must be signed, and the signature contains the name of the service. For managed clusters, it's `es`, and for Serverless `aoss`. With the wrong one, you also get `403`.

### 11. New data isn't visible immediately

If you store a document, it doesn't appear in the search right away. OpenSearch collects changes and makes them visible at intervals. With managed clusters, this is often about one second. With Serverless, it's about five seconds in the NextGen version, and up to a minute in a Classic vector collection.

For RAG, this doesn't matter. But if your test stores a document and searches for it immediately, it will fail, although everything is right.

### 12. Aliases: changing the index without interruption

You want to use a new embedding model or divide differently. For this, all vectors have to be calculated again. This takes hours. Should your application be offline during that time?

No. Your application doesn't search in `docs-v1` directly but in an **alias**, a second name such as `docs-current`. In the background, you build `docs-v2`, test it, and then let the alias point to it. The change takes a moment. If something is wrong, you point it back. This works with managed clusters and with Serverless. Some teams do the same with a setting in their application that contains the name of the index ([14: Step Functions and AppConfig](../topic_03_serverless_applications/14_step_functions_appconfig.md)).

```mermaid
flowchart LR
    A["application"] --> N["alias: documents"]
    N -->|"today"| V1["documents-v1"]
    N -.->|"switched in one step"| V2["documents-v2<br/>new model, tested"]
```

**How to read this diagram**

Your application doesn't know the real name of the index. It only knows the alias `documents`.

1. **Today (solid arrow):** the alias points to `documents-v1`.
2. You need a new index, for example because you're changing the embedding model. You build `documents-v2` next to it, fill it, and test it. This may take hours. The users don't notice any of it.
3. **The switch (dotted arrow):** in one single step, the alias points to v2. The next search already uses the new index.
4. If something is wrong, you switch back just as quickly. v1 is still there.

Without an alias, you'd have to change the name in the code and deploy all the applications at the same moment.

**Remember:** give every index a version number, and only ever use the alias in the code. Do this from the first day on.

---

## PART C: Visual Learning

> These are Mermaid diagrams, which GitHub draws for you. The official page for each one is linked underneath it.

### Diagram 1: The search jumps from level to level

```mermaid
flowchart TB
    subgraph L2["Top level: few vectors, long jumps"]
        A(("start")) --> B(("7"))
    end
    subgraph L1["Middle level: more vectors"]
        B1(("7")) --> C1(("12")) --> D1(("30"))
    end
    subgraph L0["Lowest level: all vectors, small steps"]
        D0(("30")) --> E0(("31")) --> F0(("33: most similar"))
    end
    B -.->|"go down"| B1
    D1 -.->|"go down"| D0
```

**How to read this diagram**

The numbers are the names of vectors. The question is, "Which vector is the most similar to my search?" The search goes down through three levels.

1. **Top level:** there are only a few vectors here, far apart. The search jumps from the start to 7, because that's the closest one here.
2. **Middle level:** it continues at 7. There are more vectors here, and it gets closer: 12, then 30.
3. **Lowest level:** all the vectors are here. In small steps, it goes from 30 to 31 to 33. None of the neighbours is closer. Finished.

It's like a journey: first the motorway, then the country road, and at the end the small street.

With only five jumps, the search arrived at number 33, without comparing all the others. That's why it's so fast. The price: it's an approximation. In rare cases, there's an even better vector somewhere else that it passed by.

Official reference: [Approximate k-NN search (OpenSearch documentation)](https://docs.opensearch.org/docs/latest/vector-search/vector-search-techniques/approximate-knn/)

### Diagram 2: Two searches, one list

```mermaid
flowchart LR
    Q["Error E-4012<br/>when uploading"] --> K["Word search<br/>finds E-4012 exactly"]
    Q --> E["Titan"] --> V["Search for meaning<br/>finds upload problems"]
    K --> N["Bring the scores<br/>to one scale"]
    V --> N
    N --> R["One common list"]
```

**How to read this diagram**

One question goes two ways at the same time.

1. **Above, the word search:** it finds the pages in which exactly `E-4012` appears. It doesn't understand what uploading is about.
2. **Below, the search for meaning:** Titan turns the question into numbers, and the search finds pages about problems with uploading. But for it, `E-4012` and `E-4013` look nearly the same.
3. The two return scores on different scales, for example 14.2 and 0.83. So they first have to be brought to one scale.
4. Then they're put together into one common list.

The page that explains E-4012 when uploading is near the top in **both** lists, and so it comes first in the common one.

**Remember:** codes, names and product numbers need the word search. Descriptions in one's own words need the search for meaning. Real questions contain both.

Official reference: [The next generation of Amazon OpenSearch Serverless (AWS Big Data blog)](https://aws.amazon.com/blogs/big-data/the-next-generation-of-amazon-opensearch-serverless-built-from-the-ground-up-for-agents/)

---

## PART D: AI Engineering Use Case

### The business problem

A software company offers its 800 business customers an assistant: "Ask our documentation." Each customer uploads their own instructions and support cases. In total, that's 40 million chunks. Users look for both error codes and normal questions. No customer may ever see anything belonging to another. A search should take less than 300 milliseconds. During the day, there's a lot of traffic, and at night almost none.

### The design

```mermaid
flowchart TB
    UP["Customer uploads files"] --> SQS["Queue"] --> ING["Lambda: divide,<br/>create embeddings"]
    ING -->|"writes with tenant_id"| OS["OpenSearch<br/>one index"]
    U["User, signed in"] --> API["API"]
    API -->|"hybrid search<br/>+ filter tenant_id"| OS
    OS -->|"30 candidates"| RR["Sort more precisely"]
    RR -->|"the best 5"| LLM["LLM answers"]
```

**How to read this diagram**

There are two ways again: files on the left, questions on the right.

**Files:** a customer uploads files. They wait in a queue, and a function divides them, creates the embeddings, and writes them into the index. It writes the **`tenant_id`** with each chunk.

**Questions:**

1. The user is signed in, so the API knows which company they belong to.
2. It searches for words and meaning at the same time, with the filter `tenant_id`. The value comes from the login.
3. OpenSearch returns 30 candidates.
4. A reranker looks at them more closely and keeps the best 5.
5. The LLM answers with these.

All the customers are in **one** index. Only the `tenant_id` separates them. That's cheap, but the filter must never be missing. So write it in one single place in the code that every search has to go through.

### Building it, decision by decision

**First: is OpenSearch the right choice?** The questions contain error codes, so the word search is indispensable. 40 million chunks are a lot. There are many filters and users. All this speaks for OpenSearch.

**Second: Serverless or your own cluster?** At night, there's hardly any traffic, and nobody in the team has experience with running clusters. So Serverless, in the NextGen version. The team accepts that the first search in the morning is slow, and solves it with a small program that sends a test search at 7:30.

**Third: one index for everyone or one for each?** 800 separate indexes would be strictly separated but hard to manage, and most would be tiny. So there's one common index with the field `tenant_id` and a filter. Three large customers with special contracts get their own.

**Fourth: how do they make sure that nobody forgets the filter?** This is the most dangerous point in the whole design. A single place in the code without the filter, and customer data appears at a competitor. So there's exactly **one** function for searching. It requires the customer ID, takes it from the login and fails if it's missing. Nobody accesses OpenSearch directly. An automatic test stores a secret word for customer A and searches for it as customer B. It must find nothing.

**Fifth: how do the results get better?** The search returns 30 candidates. A reranker ([sub-topic 24](24_retrieval_techniques.md)) sorts them more precisely, and only five go to the LLM. This makes the answers better and the prompt shorter.

### What can go wrong

**A new customer uploads 200,000 documents at once.** OpenSearch answers with `429`, too many requests. The queue holds back the rest, and the function writes in larger packages and waits in between. The other customers don't notice.

**The filter is outside the `knn` part.** Small customers suddenly get no results. The team finds the cause because the test with a small customer fails.

**The company changes the embedding model.** It builds a second index, fills it over two days, compares both with 300 questions and only then switches.

---

## PART E: Integration with AI Engineering Technologies

In this part, you build the search for the documentation assistant from Part D, small enough to understand every line. The files import each other, so they all belong in one folder. How to create the collection and run them is described in Part F.

### os_client.py: a signed connection

```python
"""os_client.py: the connection to your collection"""
import os

import boto3
from opensearchpy import OpenSearch, RequestsAWSV4SignerAuth, RequestsHttpConnection

REGION = os.getenv("AWS_REGION", "ap-south-1")
ENDPOINT = os.environ["OPENSEARCH_ENDPOINT"]
INDEX = "docs-v1"                # the real name, used for writing
ALIAS = "docs-current"           # the second name, used for searching
PIPELINE = "words-and-meaning"

credentials = boto3.Session().get_credentials()
client = OpenSearch(
    hosts=[ENDPOINT],
    http_auth=RequestsAWSV4SignerAuth(credentials, REGION, "aoss"),
    connection_class=RequestsHttpConnection,
    timeout=60,
)
```

OpenSearch has its own Python package, `opensearch-py`. It isn't part of boto3, because OpenSearch also runs outside AWS. boto3 is only needed for two things here: it finds your credentials, and later it calls the embedding model.

- **`RequestsAWSV4SignerAuth`** signs every request with your credentials, just as boto3 does for all other services. So there's no separate user name and password. The word `"aoss"` is the name of the service inside the signature, and it stands for Amazon OpenSearch Serverless. For a managed cluster, it's `"es"`, a leftover from the time when the service was called Elasticsearch. With the wrong word, you get a `403`, and the message doesn't tell you the reason.
- **`timeout=60`** is higher than usual. If nobody has searched for ten minutes, NextGen has switched off its computing power. The first request then waits 10 to 30 seconds until it's back. With a short timeout, your program would give up just before the answer arrives.
- **`client`** is created once, when the file is loaded, and all the other files use the same one. It keeps its connections open. If you created a new client for every search, every search would first have to build up a new encrypted connection.
- **`INDEX` and `ALIAS`** are the two names from [Part B, section 12](#12-aliases-changing-the-index-without-interruption). The program that writes uses the real name. The program that searches uses only the alias.

### create_index.py: the index, the alias and the pipeline

```python
"""create_index.py: prepares everything that the search needs, runs once per index"""
from os_client import ALIAS, INDEX, PIPELINE, client

client.indices.create(index=INDEX, body={
    "settings": {"index.knn": True},
    "mappings": {"properties": {
        "text": {"type": "text"},
        "tenant_id": {"type": "keyword"},
        "doc_id": {"type": "keyword"},
        "number": {"type": "integer"},
        "updated": {"type": "date"},
        "model_id": {"type": "keyword"},
        "embedding": {"type": "knn_vector", "dimension": 1024, "space_type": "cosinesimil"},
    }},
})

if not client.indices.exists_alias(name=ALIAS):
    client.indices.put_alias(index=INDEX, name=ALIAS)

client.search_pipeline.put(id=PIPELINE, body={
    "phase_results_processors": [{"normalization-processor": {
        "normalization": {"technique": "min_max"},
        "combination": {"technique": "arithmetic_mean", "parameters": {"weights": [0.3, 0.7]}},
    }}],
})
print(f"{INDEX} is ready.")
```

The program does three things.

**It creates the index.** The kinds of fields are the ones from [Part B, section 2](#2-the-mapping-what-kind-of-field-is-it). `space_type` says how similarity is measured, here with the cosine. There's no `method` with `hnsw`, `m` and `ef_construction` in this version, because a NextGen collection chooses these settings by itself. It also makes the vectors 32 times smaller by default, which saves memory and money. If your measurements show that good results are missing, add `"compression_level": "8x"` or `"1x"` to the field `embedding`. On a managed cluster, you write the complete `method` part from Part B instead.

**It sets the alias,** but only if there isn't one yet. The first index gets it at once. When you later create `docs-v2`, the alias still points to `docs-v1`, and your users don't notice that something new is being built.

**It creates the search pipeline.** This is a small processing step that OpenSearch runs between searching and answering. Ours takes the scores of both searches, converts each list to the range from 0 to 1 (`min_max`), and adds them up. The two weights belong to the two searches in the order in which you'll write them down: 0.3 for the words and 0.7 for the meaning. These numbers are a common starting point and not a law. Later, you test other values with your own questions.

### ingest.py: from chunks to searchable documents

```python
"""ingest.py: creates the embeddings and stores the chunks"""
import json

import boto3
from opensearchpy import helpers

from os_client import INDEX, REGION, client

MODEL_ID = "amazon.titan-embed-text-v2:0"
bedrock = boto3.client("bedrock-runtime", region_name=REGION)


def embed(text: str) -> list[float]:
    body = json.dumps({"inputText": text, "dimensions": 1024, "normalize": True})
    response = bedrock.invoke_model(modelId=MODEL_ID, body=body)
    return json.loads(response["body"].read())["embedding"]


def documents(chunks: list[dict]):
    for chunk in chunks:
        yield {
            "_index": INDEX,
            "_id": f"{chunk['tenant_id']}:{chunk['doc_id']}:{chunk['number']}",
            **chunk,
            "model_id": MODEL_ID,
            "embedding": embed(chunk["text"]),
        }


if __name__ == "__main__":
    with open("chunks.jsonl", encoding="utf-8") as file:
        chunks = [json.loads(line) for line in file if line.strip()]
    stored, _ = helpers.bulk(client, documents(chunks), chunk_size=200, max_retries=5)
    print(f"{stored} chunks stored in {INDEX}")
```

`embed` is the function that you know from [17: Embeddings](../topic_04_bedrock/17_bedrock_embeddings.md). The number 1024 has to be the same as `dimension` in the index.

**`helpers.bulk`** doesn't send every document on its own. It collects 200 of them and sends them in one request. This is many times faster, because the way over the network is needed only once. `max_retries=5` helps with large amounts: if OpenSearch says `429` for some documents, the helper waits two seconds, then four, then eight, and sends exactly these documents again.

**`_id`** is a name that you build yourself from the customer, the document and the number of the chunk. This makes the program repeatable. If you run it twice, the second run overwrites the first one. Without your own `_id`, OpenSearch would invent a new one each time, and after three runs, every chunk would be there three times. The user would then get the same sentence three times in the results. NextGen supports your own IDs for vectors. In a Classic vector collection, that isn't possible. There, you have to search for the old chunks and delete them before you load a document again.

**`documents`** is a generator. It creates each embedding only when `helpers.bulk` asks for the next document. So even with 100,000 chunks, there are never more than a few hundred in the memory of your computer.

### search.py: three searches, and none without a customer

```python
"""search.py: the only place in the application that searches"""
from ingest import embed
from os_client import ALIAS, PIPELINE, client

FIELDS = ["text", "doc_id", "updated"]


def only(tenant_id: str) -> dict:
    if not tenant_id:
        raise ValueError("A search without a tenant isn't allowed.")
    return {"term": {"tenant_id": tenant_id}}


def by_words(question: str, tenant_id: str) -> dict:
    return {"bool": {"must": {"match": {"text": question}}, "filter": only(tenant_id)}}


def by_meaning(question: str, tenant_id: str, k: int) -> dict:
    return {"knn": {"embedding": {"vector": embed(question), "k": k, "filter": only(tenant_id)}}}


def run(query: dict, k: int, **options) -> list[dict]:
    body = {"size": k, "_source": FIELDS, "query": query}
    hits = client.search(index=ALIAS, body=body, params=options)["hits"]["hits"]
    return [{"score": round(hit["_score"], 3), **hit["_source"]} for hit in hits]


def word_search(question: str, tenant_id: str, k: int = 5) -> list[dict]:
    return run(by_words(question, tenant_id), k)


def vector_search(question: str, tenant_id: str, k: int = 5) -> list[dict]:
    return run(by_meaning(question, tenant_id, k), k)


def hybrid_search(question: str, tenant_id: str, k: int = 5) -> list[dict]:
    queries = [by_words(question, tenant_id), by_meaning(question, tenant_id, 50)]
    return run({"hybrid": {"queries": queries}}, k, search_pipeline=PIPELINE)
```

Read this file from the top. `only` builds the filter for one customer, and it refuses to work without one. `by_words` and `by_meaning` each build one kind of query, and both call `only`. `run` sends the query to OpenSearch and turns the long answer into a short list. The last three functions are what the rest of your program uses.

- **There's no function without `tenant_id`.** This is the fourth decision from Part D in code. Whoever wants to search has to say for whom. If the value is empty, there's an error, and that's much better than a result with the data of all customers.
- **The filter stands inside `knn`.** You know the reason from [Part B, section 6](#6-filtering-before-or-after). If you moved it out, small customers would suddenly get empty results.
- **`"_source": FIELDS`** limits what comes back. The vector with its 1,024 numbers isn't needed any more after the search, and it would only make the answer slow.
- **`by_meaning(question, tenant_id, 50)`** fetches 50 candidates for the hybrid search and not only 5. A document that's in place 20 by meaning and in place 1 by words should have a chance to get to the top. With 5 candidates, it wouldn't even be in the list.
- **`search_pipeline=PIPELINE`** switches the pipeline on. If you forget it, there's no error message, but nobody has brought the two lists together. You then get strange scores and an order that makes no sense.

You can also combine the two lists by rank, with RRF. A managed cluster has a ready-made processor for this, starting with version 2.19. For Serverless, the documentation names only the way with converted scores. If you want RRF there, you run both searches and combine the lists in your own code. How this works is explained in [24: Hybrid search and reranking](24_retrieval_techniques.md).

### compare.py: see the difference yourself

```python
"""compare.py: what does each kind of search put in first place?"""
from search import hybrid_search, vector_search, word_search

QUESTIONS = [
    "What does E-4012 mean?",
    "Why can't I send my film?",
    "I get E-4012 when I send my film",
]
SEARCHES = {"words": word_search, "meaning": vector_search, "both": hybrid_search}

for question in QUESTIONS:
    print(f"\n{question}")
    for name, search in SEARCHES.items():
        hits = search(question, "acme", k=1)
        print(f"  {name:8}", hits[0]["text"] if hits else "(nothing found)")
```

Before you believe any article about hybrid search, run something like this with **your** texts and **your** questions. Ten questions are enough for a first impression. For a decision, you need a list with the right answers and a number at the end. That's the subject of [Evaluating RAG](../../08_evals_and_observability/topic_02_evaluating_systems/05_rag_evaluation.md).

### api.py: questions from signed-in users

```python
"""api.py: search and answer for the users of one company"""
from typing import Annotated

import boto3
from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

from os_client import REGION
from search import hybrid_search

MODEL_ID = "in.anthropic.claude-haiku-5-5"
RULES = ("Answer only with the numbered sections, and name them like this: [1]. "
         "If the answer isn't in them, say that you don't know.")
bedrock = boto3.client("bedrock-runtime", region_name=REGION)
app = FastAPI()


class Question(BaseModel):
    text: str = Field(min_length=1, max_length=1000)


def current_tenant() -> str:
    # In production, the token of the login is checked here, and the company is read from it.
    return "acme"


Tenant = Annotated[str, Depends(current_tenant)]


@app.post("/search")
def search(question: Question, tenant_id: Tenant) -> list[dict]:
    return hybrid_search(question.text, tenant_id)


@app.post("/ask")
def ask(question: Question, tenant_id: Tenant) -> dict:
    hits = hybrid_search(question.text, tenant_id)
    if not hits:
        return {"answer": "I didn't find anything about this.", "sources": []}
    sections = "\n\n".join(f"[{number}] {hit['text']}" for number, hit in enumerate(hits, start=1))
    response = bedrock.converse(
        modelId=MODEL_ID,
        system=[{"text": RULES}],
        messages=[{"role": "user", "content": [{"text": f"{sections}\n\nQuestion: {question.text}"}]}],
        inferenceConfig={"maxTokens": 1000},
    )
    blocks = response["output"]["message"]["content"]
    answer = "".join(block["text"] for block in blocks if "text" in block)
    return {"answer": answer, "sources": [hit["doc_id"] for hit in hits]}
```

The user sends only the text of the question. The customer comes from `current_tenant`, and in a real application, this function reads it from the checked token ([40: Authentication and CI/CD](../topic_09_production_architecture/40_auth_cicd_aws.md)). If you accepted `tenant_id` as a field of the question, anybody could write the name of another company there, and the best filter in the world wouldn't help.

There are two endpoints for a reason. `/ask` is what the users need. `/search` shows the sections with their scores, and with it you find out whether a bad answer comes from the search or from the model. In production, only your own team should be able to call it.

### LangChain: your own search as a retriever

In many tutorials, you'll find the class `OpenSearchVectorSearch` from the package `langchain-community`. This package is [no longer maintained](https://github.com/langchain-ai/langchain-community/issues/674), so don't start anything new with it. You don't need it either, because LangChain accepts any search that you wrap in a small class:

```python
"""retriever.py: hands your own search over to LangChain"""
from langchain_core.callbacks import CallbackManagerForRetrieverRun
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever

from search import hybrid_search


class TenantRetriever(BaseRetriever):
    tenant_id: str
    k: int = 5

    def _get_relevant_documents(
        self, query: str, *, run_manager: CallbackManagerForRetrieverRun
    ) -> list[Document]:
        hits = hybrid_search(query, self.tenant_id, self.k)
        return [Document(page_content=hit["text"], metadata={"doc_id": hit["doc_id"]}) for hit in hits]


if __name__ == "__main__":
    retriever = TenantRetriever(tenant_id="acme", k=2)
    for document in retriever.invoke("Why can't I send my film?"):
        print(document.metadata["doc_id"], document.page_content)
```

`BaseRetriever` asks for exactly one thing: a method `_get_relevant_documents` that receives a question and returns a list of `Document`. Everything else, such as `invoke` or the use in a chain, then comes from LangChain. This way has a big advantage. There's still only one search in your application, and `tenant_id` has no default value, so nobody can create a retriever without a customer.

### LangGraph: try again if the results are poor

In a graph, `hybrid_search` becomes a node. The next node checks whether the sections really fit the question, for example with a small model that answers yes or no. If they don't fit, a third node writes the question in other words, and the search runs once more. Put a limit of two rounds on it, because otherwise the program searches forever for something that isn't in the documents. How nodes and conditions are built is shown in [LangGraph basics](../../09_agents_and_mcp/topic_02_langgraph_and_multi_agent/05_langgraph_basics.md).

### Bedrock Knowledge Bases: the same database, filled by AWS

A Knowledge Base ([sub-topic 18](../topic_04_bedrock/18_bedrock_knowledge_bases.md)) can also store its vectors in an OpenSearch collection. You tell it which field contains the vector, which one the text, and which one the metadata. Bedrock then does the reading, dividing and embedding, and you can still send your own queries directly to the same index. This is a good middle way for teams that don't want to program the loading but need special searches.

### Where this code runs

`api.py` runs in a container or in a Lambda function with its own role. `ingest.py` runs somewhere else, for example in a Lambda function behind a queue as in Part D, with another role that may write. If the API is ever attacked, the attacker can then read at most, and can't change or delete the index.

---

## PART F: Practical Implementation

> **BILLABLE, please read this first:** OpenSearch Serverless is paid by computing units (OCU) per hour, plus storage. [AWS's own example](https://aws.amazon.com/opensearch-service/pricing/) uses 0.24 US dollars for one unit and one hour in the USA. While you're working on this lab, about three units can be active, so expect less than 100 rupees an hour. In the **NextGen** version, this stops after ten minutes without a request. In the **Classic** version, it doesn't stop at all, and an empty collection [costs about 350 US dollars a month](https://aws.amazon.com/blogs/networking-and-content-delivery/private-ai-agent-with-websocket-streaming-over-cloudfront-vpc-origins-and-the-next-generation-of-opensearch-serverless-for-knowledge-retrieval/). So check the version when you create it, and delete everything on the same day.

You'll create a collection with a fixed upper limit, load six chunks of two companies, compare three kinds of search, prove that the companies can't see each other's data, and watch how the collection switches itself off.

### Step 1: What you need

- the profile `learn` from [Set up your AWS account](../topic_01_foundations_and_iam/00_set_up_aws.md)
- access to Titan Text Embeddings V2 and, for `api.py`, to a chat model
- the Python packages: `python -m pip install "boto3[crt]" opensearch-py langchain-core fastapi uvicorn pytest`
- a folder with the files from Part E and three more that you create below:

```text
search-lab/
├── os_client.py
├── create_index.py
├── ingest.py
├── search.py
├── compare.py
├── api.py
├── retriever.py
├── chunks.jsonl         step 5
├── test_search.py       step 6
└── switch.py            step 8
```

### Step 2: Create the collection in the console

1. Open **Amazon OpenSearch Service** and check that Mumbai is selected as the Region. On the left, choose **Serverless** and then **Collections**, and then **Create collection**.
2. Look at the field **Serverless generation**. It has to say **NextGen**. If it says Classic, switch it.
3. Call the collection `search-lab`, and choose the type **Vector search**.
4. As the creation method, choose **Standard create**. There's also Express create, which needs only a name. But with it, the upper limit for the computing power is 96 units, and we want a much smaller one.
5. For the **collection group**, create a new one with the name `search-lab-group`. Collections in one group share their computing power. Leave the two minimum values empty, or enter 0. Enter **2** for the maximum of indexing and **2** for the maximum of search. This is your protection: whatever goes wrong in your program, it can't use more than four units at the same time.
6. For the **encryption**, keep the key that AWS owns.
7. For the **network access**, keep public access switched on. "Public" only means that the address can be reached from the internet. Nobody can read anything without a signed request and an entry in the next policy.
8. For the **data access**, create a new policy with the name `search-lab-data`. Add your own user as the principal, for example `learn-admin`. Select all permissions for the collection and for the indexes.
9. If the page asks for an OpenSearch application, accept the suggestion. That's the web interface in which you can look at your data.
10. Submit it, and wait until the status is **Active**.

You've now set all three rules from [Part B, section 10](#10-who-may-access-it): the network in point 7, the data access in point 8, and the right in IAM that your administrator user already has.

### Step 3: Look at it with commands

```shell
aws opensearchserverless batch-get-collection --names search-lab --profile learn
aws opensearchserverless list-access-policies --type data --profile learn
```

The first command shows the status, the ID and the `collectionEndpoint`. This is the address for your programs. For a NextGen collection, it ends with `.aoss.ap-south-1.on.aws`. If yours ends with `.aoss.amazonaws.com`, you've created a Classic collection. Delete it, and begin again with step 2.

### Step 4: Tell your terminal the profile and the address

**Windows (PowerShell):**

```powershell
$env:AWS_PROFILE = "learn"
$env:OPENSEARCH_ENDPOINT = "https://YOUR_COLLECTION_ID.aoss.ap-south-1.on.aws"
```

**Mac and Linux:**

```bash
export AWS_PROFILE=learn
export OPENSEARCH_ENDPOINT="https://YOUR_COLLECTION_ID.aoss.ap-south-1.on.aws"
```

### Step 5: Load six chunks and compare

Create a file called `chunks.jsonl`:

```json
{"tenant_id": "acme", "doc_id": "upload-guide", "number": 1, "updated": "2026-11-02", "text": "Error E-4012 appears when a file is larger than 100 MB. Compress it or divide it into parts."}
{"tenant_id": "acme", "doc_id": "upload-guide", "number": 2, "updated": "2026-11-02", "text": "Error E-4015 appears when the upload takes longer than five minutes. Check your internet connection."}
{"tenant_id": "acme", "doc_id": "video-guide", "number": 1, "updated": "2026-10-14", "text": "Videos can only be uploaded in the formats MP4 and MOV. Convert other formats first."}
{"tenant_id": "acme", "doc_id": "account", "number": 1, "updated": "2026-09-30", "text": "To get a new API key, open the settings and choose Security."}
{"tenant_id": "globex", "doc_id": "upload-guide", "number": 1, "updated": "2026-11-20", "text": "At Globex, error E-4012 already appears with files larger than 25 MB."}
{"tenant_id": "globex", "doc_id": "contract", "number": 1, "updated": "2026-08-01", "text": "Globex pays 18 percent less because of its contract over three years."}
```

Now run the three programs one after the other:

```shell
python create_index.py
python ingest.py
python compare.py
```

Wait about 15 seconds between the second and the third one. New documents and new pipelines aren't visible at once.

This is what you should see, and why:

- **"What does E-4012 mean?"** The search for words finds the section about E-4012 with certainty. The search for meaning may find it too, or it may take the one about E-4015, because both sentences are nearly the same for it.
- **"Why can't I send my film?"** The search for words is helpless. In the documents, it says "upload" and "video", not "send" and "film". Perhaps it finds something because of a small word such as "I", and that's pure chance. The search for meaning finds the section about videos or the one about large files.
- **"I get E-4012 when I send my film"** contains both. The combined search should put the section about E-4012 first.

If one of the results surprises you, that's not a mistake in your program. With six chunks, chance plays a big role. Add ten sentences of your own, and compare again.

### Step 6: Prove that the companies stay separate

```python
"""test_search.py: nobody sees the data of another company"""
import pytest

from search import hybrid_search, vector_search, word_search

SEARCHES = [word_search, vector_search, hybrid_search]


@pytest.mark.parametrize("search", SEARCHES)
def test_acme_never_sees_globex(search):
    hits = search("How much does Globex pay because of its contract?", "acme", k=10)
    assert all("Globex" not in hit["text"] for hit in hits)


@pytest.mark.parametrize("search", SEARCHES)
def test_a_search_without_a_customer_fails(search):
    with pytest.raises(ValueError):
        search("anything", "")
```

```shell
python -m pytest test_search.py
```

The first test asks as Acme for exactly the sentence that only Globex may see. This is the attack that you're afraid of, written down as a test. Try to break it: remove the filter in `by_meaning`, and run it again. Now it fails. A test that can't fail doesn't prove anything, so always check this once.

Then start the API, and ask it a question on the page `http://127.0.0.1:8000/docs`:

```shell
python -m uvicorn api:app
```

### Step 7: Watch how it switches itself off

```shell
aws opensearchserverless batch-get-collection-group --names search-lab-group --profile learn
```

Under `currentCapacity`, you see how many units are running for indexing and for search. Drink a cup of tea for more than ten minutes, and run the command again. Both should be 0. Now run `python compare.py`. The first answer takes 10 to 30 seconds, and the following ones are fast again. This is exactly what the first user in the morning would experience.

### Step 8: Change the index without an interruption

```python
"""switch.py: lets the alias point to another index in one step"""
import sys

from os_client import ALIAS, client

old, new = sys.argv[1], sys.argv[2]
client.indices.update_aliases(body={"actions": [
    {"remove": {"index": old, "alias": ALIAS}},
    {"add": {"index": new, "alias": ALIAS}},
]})
print(f"{ALIAS} now points to {new}")
```

Write `INDEX = "docs-v2"` in `os_client.py`, and run `create_index.py` and `ingest.py` again. There are now two indexes, and `compare.py` still uses the old one. Then switch:

```shell
python switch.py docs-v1 docs-v2
```

Both actions are in **one** request, so there's no moment in which the alias points nowhere. To go back, call the same program with the two names exchanged.

### Step 9: Which permissions does your application need?

Your administrator user may do everything. An application should get much less, and it needs its permissions in **two** places.

**First in IAM.** The role needs this one right for the collection. It opens the door to the address:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "aoss:APIAccessAll",
      "Resource": "arn:aws:aoss:ap-south-1:YOUR_ACCOUNT_ID:collection/YOUR_COLLECTION_ID"
    }
  ]
}
```

**Then in the data access policy of the collection.** It says what the role may do with the data. Here, the program that loads and the API that searches get different rights:

```json
[
  {
    "Description": "The program that loads the documents",
    "Rules": [
      {
        "ResourceType": "index",
        "Resource": ["index/search-lab/docs-*"],
        "Permission": ["aoss:CreateIndex", "aoss:DescribeIndex", "aoss:UpdateIndex", "aoss:WriteDocument"]
      },
      {
        "ResourceType": "collection",
        "Resource": ["collection/search-lab"],
        "Permission": ["aoss:CreateCollectionItems", "aoss:DescribeCollectionItems", "aoss:UpdateCollectionItems"]
      }
    ],
    "Principal": ["arn:aws:iam::YOUR_ACCOUNT_ID:role/search-ingest"]
  },
  {
    "Description": "The API that answers questions",
    "Rules": [
      {
        "ResourceType": "index",
        "Resource": ["index/search-lab/docs-*"],
        "Permission": ["aoss:DescribeIndex", "aoss:ReadDocument"]
      }
    ],
    "Principal": ["arn:aws:iam::YOUR_ACCOUNT_ID:role/search-api"]
  }
]
```

The rights for the collection are needed for the alias and the pipeline. The API doesn't have them, and it can't write or delete anything. Both roles also need `bedrock:InvokeModel` for the embedding model. After a change, wait about a minute until the policy works.

### Step 10: Network

For learning, the public address is fine. In production, your application runs in a private subnet, and the collection should be reachable only from there. For this, you create an interface endpoint in your VPC. For NextGen, the name of the service is `com.amazonaws.ap-south-1.aoss-data`. Then you change the network policy of the collection from public to this endpoint. For a managed cluster, you choose "VPC access" when you create it, and protect it with a security group ([6: Amazon VPC](../topic_02_storage_compute_network/06_amazon_vpc.md) and [7: Security Groups](../topic_02_storage_compute_network/07_security_groups.md)).

### Step 11: The security rules that matter most

1. **Take the customer from the checked login,** and put the filter in one single function. For customers with strict contracts, use a separate index or a separate collection.
2. **Give reading and writing to different roles,** as in step 9.
3. **Encrypt with your own KMS key** if the texts are sensitive. You choose the key when you create the collection, and it can't be changed later without building a new one ([9: AWS KMS](../topic_02_storage_compute_network/09_aws_kms.md)).
4. **On a managed cluster, switch on fine-grained access control.** With it, you can give rights for single indexes, documents and fields.
5. **Record who searched for what.** CloudTrail records the changes to collections and policies, and your own application should log each search with user and customer, but without the text of sensitive questions.

### Step 12: Errors you'll probably meet

| Error message | What it means | What to do |
|---|---|---|
| `403` on every request | The role isn't in the data access policy, or `aoss:APIAccessAll` is missing | Check both places from step 9, and wait a minute after a change |
| `403` although both are right | The signature has the wrong service name or the wrong Region | Use `aoss` for Serverless and `es` for a managed cluster |
| `ConnectionTimeout` on the first request | The collection was switched off, or your network can't reach it | Try again after 30 seconds. If it stays like this, look at the network policy |
| `resource_already_exists_exception` | The index has already been created | Use the next version number, or delete the old index |
| `mapper_parsing_exception` that mentions the dimension | The vector has another length than the field | Compare `dimensions` in `embed` with `dimension` in the index |
| `index_not_found_exception` for `docs-current` | There's no alias yet | Run `create_index.py`, and wait a few seconds |
| Fewer results than `k` with a filter | The filter is outside the `knn` part, or the customer really has only a few documents | Move the filter inside |
| A new document isn't found | It isn't visible yet: about 5 seconds with NextGen, and up to a minute with Classic | Wait, and don't search directly after storing in your tests |
| `429 Too Many Requests` | More requests than the units can handle | Send larger packages, wait between them, or raise the maximum of the group |

### Step 13: How to find the cause

**Compare the three searches.** If the words find the right section and the meaning doesn't, the embedding or the way of dividing is the problem. If neither finds it, the document perhaps isn't in the index at all.

**Look directly at the documents.** In the web interface of OpenSearch, or with `client.search` and the query `{"match_all": {}}`, you see what's really stored. Is the `tenant_id` right? Is the text complete?

**Ask for the reason of a score.** `client.explain` shows for one document and one query how its score was calculated. This works well for the search for words.

**Watch the numbers in CloudWatch.** For Serverless, look at the units for indexing and search and at the duration of the searches. If the units are always at the maximum, your limit is too low.

### Step 14: What costs money

You pay for the computing units while they run and for the storage all the time. These decisions have the biggest effect:

- **The version.** NextGen suits everything with breaks: offices, tests, most internal assistants. For a large load around the clock, a managed cluster with reserved machines can be cheaper. Calculate both.
- **The maximum of the group.** Without a limit from you, it's 96 units for indexing and 96 for search.
- **One group for several small collections.** They share the units instead of each one starting its own.
- **The size of the vectors.** 512 dimensions need half as much space as 1,024. On a managed cluster, you can additionally store the numbers less precisely or keep a part of the vectors on disk.
- **Forgotten collections.** Look at the list once a month, and delete what nobody uses.

### Step 15: Clean-up, please don't skip it

First the collection, then the group, and then the policies. You find the two IDs in the answers of the first two commands:

```shell
aws opensearchserverless batch-get-collection --names search-lab --query "collectionDetails[0].id" --output text --profile learn
aws opensearchserverless batch-get-collection-group --names search-lab-group --query "collectionGroupDetails[0].id" --output text --profile learn
aws opensearchserverless delete-collection --id YOUR_COLLECTION_ID --profile learn
aws opensearchserverless delete-collection-group --id YOUR_GROUP_ID --profile learn
aws opensearchserverless delete-access-policy --name search-lab-data --type data --profile learn
```

The group can only be deleted when the collection is really gone, so wait a moment between the two commands. The console also created one policy for the encryption and one for the network. You find their names with these commands, and you delete them with `delete-security-policy` or on the page **Security** in the console:

```shell
aws opensearchserverless list-security-policies --type encryption --profile learn
aws opensearchserverless list-security-policies --type network --profile learn
```

If you created an interface endpoint in step 10, delete it too, because it costs something every hour. In the end, `aws opensearchserverless list-collections --profile learn` should show an empty list. Look at your bill on the next day.

### Development versus production

| While you're learning or developing | In production |
|---|---|
| Public address, key from AWS | Interface endpoint, your own KMS key, narrow data access policies |
| One index that you create again at any time | Indexes with version numbers, and an alias that's switched |
| The settings that OpenSearch chooses | Settings that were compared with your own questions, for quality and for speed |
| You look at the results yourself | A list of questions with the right sections runs with every change, and an alarm watches duration and units |
| The first search of the day is slow | A small program sends a search before work begins, or the group has a minimum above 0 |

---

## PART G: Interview Preparation

**Question 1: How does vector search work in OpenSearch?**

**Answer:**
"I create an index in which k-NN is switched on. It has a field of the type `knn_vector`, and its dimension has to match my embedding model exactly. I also decide how similarity is measured, usually with the cosine, and sometimes with the Euclidean distance or the inner product. On a managed cluster, I choose the method, normally HNSW, and the engine, which is Faiss or Lucene. On the new Serverless version, the service chooses these settings itself. When I store a document with its text, its metadata and its vector, OpenSearch connects the vector with its most similar neighbours. For a question, I create the embedding with the same model and send a k-NN query with the vector, the number of results and a filter. OpenSearch then jumps from neighbour to neighbour and returns the closest documents. It's an approximate search, so it can miss one from time to time, but it looks at only a tiny part of all vectors. I can also combine it with the classic search for words in a hybrid query."

**Why:**
OpenSearch is one of the most common vector stores on AWS. The interviewer wants to hear that you know the whole way, from the index to the query, and that you know it's an approximation.

**Real-world example:**
A software company searches through 40 million sections of documentation. It uses HNSW with a filter for the customer, and combines words and meaning because its users often type error codes.

**Possible follow-up question:**
What do `m`, `ef_construction` and `ef_search` control?

**Follow-up answer:**
"`m` is the number of neighbours that each vector is connected with. More connections make the search more reliable but need more memory. `ef_construction` says how many candidates are looked at when the connections are built. A higher value gives a better index, and building it takes longer. `ef_search` says how many candidates are looked at during a search. A higher value finds more of the right results but takes more time. I begin with the default values. Then I measure with my own questions how many of the exact results are found and how long it takes, and I usually change `ef_search` first, because I don't have to build the index again for it."

---

**Question 2: Why use hybrid search, and how do you combine keyword and vector scores?**

**Answer:**
"The two searches make different mistakes. The search for meaning understands that 'send a film' and 'upload a video' are similar, but an error code or a product number means nothing to it. BM25, the search for words, finds an exact code with certainty, but it's helpless when somebody uses other words. So I run both and combine the lists. I can't simply add the scores, because BM25 has no upper limit and gives values such as 14 or 27, while the similarity of vectors stays in a small range. In OpenSearch, I use a search pipeline that converts both lists to the range from 0 to 1 and then adds them with weights, for example 0.3 for words and 0.7 for meaning. The other way is reciprocal rank fusion, which looks only at the places in the lists. I find the best weights with a set of questions for which I know the right sections."

**Why:**
Hybrid search is one of the most effective improvements for RAG in production. The question also shows whether you've understood why scores can't be compared.

**Real-world example:**
In a support search, questions with error codes were answered badly. After the team added the search for words, the right section was among the first five in 91 percent of these questions instead of 58 percent.

**Possible follow-up question:**
When would RRF be better than score normalisation?

**Follow-up answer:**
"When the scores are unreliable or look very different from question to question. RRF uses only the rank, so a single extreme score can't push everything else down. It needs almost no adjusting, and so it's my starting point. Weighted normalisation can be better if I have a good set of test questions and take the time to find the right weights. Then it also uses the information about how clearly a result won."

---

**Question 3: OpenSearch Serverless or a managed domain for a vector workload?**

**Answer:**
"It depends on how evenly the system is used and how much control I need. With Serverless, I don't plan any servers. It suits traffic that changes a lot, a quick start, and Bedrock Knowledge Bases. I'd take the newer NextGen version, because it separates computing from storage, grows within seconds and switches off its computing power after ten minutes without requests. The older Classic version charges a minimum all the time. A managed domain gives me full control over the machines, the shards, the plugins and the way vectors are compressed. With a large and steady load, it can be cheaper, especially with reserved instances. So I choose Serverless for changing or medium loads, and a managed domain for a very large, steady system, or when I need a feature that Serverless doesn't have. Before I decide, I calculate both with real numbers."

**Why:**
This question tests whether you think about costs and operation, and not only about technology.

**Real-world example:**
A team had ten Knowledge Bases for testing, each with its own Classic collection. Most of them were unused at night and at weekends. After moving them to NextGen collections in one group, the team paid only for the hours in which somebody was working.

**Possible follow-up question:**
What do you have to consider if the computing power can go down to zero?

**Follow-up answer:**
"The first request after a break is slow. The collection needs about 10 to 30 seconds until it's back. The request isn't lost, it waits. So my client needs a timeout that's long enough. If I know when people begin to work, I send a small search a few minutes earlier. And if slow first requests aren't acceptable at all, I set a minimum above zero for the search, and pay for it."

---

**Question 4: How do you implement multi-tenant isolation in an OpenSearch vector index?**

**Answer:**
"There are three ways. In the first one, all customers share an index, and every document has a field `tenant_id` of the type `keyword`. Every query then needs a filter, and it has to be inside the k-NN part. The value comes from the checked login on the server and never from the request itself. In the second one, each customer gets their own index or their own collection. This separates more strictly, and deleting a customer is easy. The third one is a mixture: many small customers share an index, and a few large ones get their own. In addition, I use data access policies on Serverless, or fine-grained access control on a managed domain, so that a role reaches only the indexes it needs. On a managed domain, document-level security can even apply the filter inside the engine. And whichever way I choose, there's exactly one function for searching, and an automatic test that tries to find the data of another customer."

**Why:**
Nearly every company that sells software to other companies has this problem. A mistake here means that customer data is seen by a competitor.

**Real-world example:**
A provider keeps 800 small customers in one shared index with a filter. Three large customers with special contracts have their own indexes and their own encryption keys.

**Possible follow-up question:**
What's the downside of an index per tenant?

**Follow-up answer:**
"The work grows with the number of customers. Each index needs memory, and each change to the mapping has to be made hundreds of times. A collection can hold up to 1,000 indexes, so there's also a hard limit. With the older architecture, separate collections were too expensive as well, because each one had a minimum price. With NextGen, unused collections cost only their storage, so one collection per customer has become realistic. But for thousands of very small customers, a shared index with a strict filter is still simpler."

---

## PART H: Production Notes and Troubleshooting

### What to do in real projects

- Keep the original texts in S3. Then you can rebuild the index at any time.
- Give indexes a version number in the name.
- Use one role for writing and another for reading. The application that answers questions doesn't need to write.
- Set an upper limit for the capacity (OCU) of Serverless, so that a mistake doesn't become expensive.
- Write documents in packages (bulk), not one by one.
- Note with each chunk which embedding model was used.

### How good is your search?

You can check whether the approximate search misses too much. Take 100 questions, search once normally and once precisely by comparing with all vectors. How many of the ten best results are the same? This number is called **recall**. If it's 95 percent or more, the index is fine. If the answers are still bad, the cause lies elsewhere, for example in the way the texts are divided.

### When something doesn't work

| What you notice | What to check |
|---|---|
| `403 Forbidden` on Serverless | Data access policy, IAM right `aoss:APIAccessAll`, service name `aoss` when signing |
| Timeout | Network policy or a missing endpoint in the VPC |
| "Dimension mismatch" when storing | The mapping and the embedding model have different numbers |
| Fewer results than desired | The filter is applied afterwards instead of in the `knn` part |
| A document can't be found right after storing | Wait. It isn't visible yet |
| Codes aren't found | Only the search for meaning is used. Add the word search |
| The filter finds too much or nothing | The field is `text` instead of `keyword` |
| The first search in the morning is very slow | NextGen was switched off. Send a test search beforehand |
| High costs without use | A Classic collection with minimum capacity |

---

## PART I: Quick Revision

**The ideas you should be able to explain in your own words:**

1. OpenSearch can search for words and for meaning, and combine both.
2. HNSW connects similar vectors with each other and jumps from neighbour to neighbour. It's very fast and finds almost always the best ones.
3. The filter belongs inside the vector search. Otherwise, small customers get empty results.
4. The scores of both searches must be brought to one scale before you combine them, or you count only the ranks.
5. Serverless Classic always costs money. NextGen can switch off its computing power.
6. With Serverless, a role needs a right in IAM **and** in the data access policy.
7. You change the embedding model with a second index that you build next to the first.

**What a real AI Engineer takes away:** choose OpenSearch because of the combination of words, meaning and filters. And write the search only once in your code, with a filter that nobody can leave out.

---

### References

- [Approximate k-NN search (OpenSearch documentation)](https://docs.opensearch.org/docs/latest/vector-search/vector-search-techniques/approximate-knn/)
- [The next generation of Amazon OpenSearch Serverless (AWS Big Data blog)](https://aws.amazon.com/blogs/big-data/the-next-generation-of-amazon-opensearch-serverless-built-from-the-ground-up-for-agents/)
- [The role of vector datastores in generative AI applications (AWS Database blog)](https://aws.amazon.com/blogs/database/the-role-of-vector-datastores-in-generative-ai-applications/)
- [Amazon OpenSearch Serverless NextGen considerations](https://docs.aws.amazon.com/solutions/latest/migration-assistant-for-amazon-opensearch-service/tdvk-serverless.html)
- [Working with vector search collections: NextGen and Classic](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless-vector-search.html)
- [Scale to zero for OpenSearch Serverless](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless-scale-to-zero.html)
- [Which operations OpenSearch Serverless supports, and which permission each one needs](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless-genref.html)
- [Hybrid search on OpenSearch Serverless](https://docs.aws.amazon.com/opensearch-service/latest/developerguide/serverless-configure-neural-search.html)
- [One collection for each customer with the NextGen version (AWS Big Data blog)](https://aws.amazon.com/blogs/big-data/implement-multi-tenant-search-with-amazon-opensearch-serverless-next-generation/)

---

**Practise:** [the exercises for Topic 5](exercises/tasks.md) cover all the sub-topics of Vector databases and RAG on AWS.

**Previous:** [21: Model Evaluation and Fine-tuning](../topic_04_bedrock/21_model_evaluation_finetuning.md) · **Next:** [23: Aurora PostgreSQL and pgvector](23_aurora_pgvector.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_05_vector_databases_and_rag/22_opensearch_vector_engine.md)*
