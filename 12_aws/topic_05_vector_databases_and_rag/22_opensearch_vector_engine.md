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

With Serverless, there's something you must know, or it will cost you money. There are two generations. **Classic**, the older one, always charges a minimum capacity, even if nobody searches. **NextGen**, the newer one and now the default on the console, can switch off its computing power after about ten minutes without use. You then pay only for storage. The first search after such a break takes some seconds longer.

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

The other settings under `method` are explained in the next section.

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

The first two are set when creating the index. You can change the third later. Begin with the default values. Only when you've **measured** that good results are missing, increase `ef_search`.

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

With Serverless, you don't have to calculate this yourself. But you pay for it, too.

### 10. Who may access it?

With **Serverless**, three things must be right, and beginners almost always forget one:

- **Network policy:** from where may the collection be reached, from the internet or only through a private endpoint?
- **Data access policy:** which IAM role may read or write which index? This is a separate rule **in OpenSearch**.
- **IAM policy:** the role additionally needs `aoss:APIAccessAll`.

So even an administrator gets a `403` if they aren't named in the data access policy.

Another trap: requests must be signed, and the signature contains the name of the service. For managed clusters, it's `es`, and for Serverless `aoss`. With the wrong one, you also get `403`.

### 11. New data isn't visible immediately

If you store a document, it doesn't appear in the search right away. OpenSearch collects changes and makes them visible at intervals. With managed clusters, this is often about one second, and with Serverless, it can take longer, up to a minute.

For RAG, this doesn't matter. But if your test stores a document and searches for it immediately, it will fail, although everything is right.

### 12. Aliases: changing the index without interruption

You want to use a new embedding model or divide differently. For this, all vectors have to be calculated again. This takes hours. Should your application be offline during that time?

No. With managed clusters, your application doesn't search in `docs-v1` directly but in an **alias**, a second name such as `docs-current`. In the background, you build `docs-v2`, test it, and then let the alias point to it. The change takes a moment. If something is wrong, you point it back. On Serverless, check whether your collection supports aliases. If not, you do the same with a setting in your application ([14: Step Functions and AppConfig](../topic_03_serverless_applications/14_step_functions_appconfig.md)).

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

### Python client with IAM signing (Serverless)

```python
# pip install opensearch-py boto3
import boto3
from opensearchpy import OpenSearch, RequestsHttpConnection, AWSV4SignerAuth

REGION = "ap-south-1"
HOST = "<collection-id>.<region>.aoss.amazonaws.com"     # use the endpoint shown for your collection
creds = boto3.Session(profile_name="learn").get_credentials()
auth = AWSV4SignerAuth(creds, REGION, "aoss")             # "es" for managed domains

client = OpenSearch(hosts=[{"host": HOST, "port": 443}], http_auth=auth, use_ssl=True,
                    verify_certs=True, connection_class=RequestsHttpConnection, timeout=30)
```

### Create index and bulk-index embeddings

```python
import json
from opensearchpy import helpers

rt = boto3.Session(profile_name="learn").client("bedrock-runtime", region_name=REGION)

def embed(text: str) -> list[float]:
    r = rt.invoke_model(modelId="amazon.titan-embed-text-v2:0",
                        body=json.dumps({"inputText": text, "dimensions": 1024, "normalize": True}))
    return json.loads(r["body"].read())["embedding"]

INDEX = "docs-v1"
client.indices.create(index=INDEX, body={
    "settings": {"index.knn": True},
    "mappings": {"properties": {
        "text": {"type": "text"}, "tenant_id": {"type": "keyword"}, "doc_id": {"type": "keyword"},
        "embedding": {"type": "knn_vector", "dimension": 1024,
                      "method": {"name": "hnsw", "space_type": "cosinesimil", "engine": "faiss"}}}}})

chunks = [("t1", "kb-1", "Error E-4012 means the upload exceeded 25 MB."),
          ("t1", "kb-2", "To reset your API key, open Settings > Security."),
          ("t2", "kb-9", "Our refund window is 14 days.")]
actions = [{"_index": INDEX, "_source": {"tenant_id": t, "doc_id": d, "text": x, "embedding": embed(x)}}
           for t, d, x in chunks]
helpers.bulk(client, actions)   # Serverless doesn't support custom _id on some collection types; let it assign IDs
```

### k-NN query with tenant filter

```python
def vector_search(question: str, tenant: str, k: int = 5):
    body = {"size": k, "_source": ["text", "doc_id"],
            "query": {"knn": {"embedding": {"vector": embed(question), "k": k,
                                            "filter": {"term": {"tenant_id": tenant}}}}}}
    return [(h["_score"], h["_source"]["text"]) for h in client.search(index=INDEX, body=body)["hits"]["hits"]]

print(vector_search("upload too big error", "t1"))
```

### Hybrid query with a normalisation pipeline

```python
client.transport.perform_request("PUT", "/_search/pipeline/hybrid-pipe", body={
    "phase_results_processors": [{"normalization-processor": {
        "normalization": {"technique": "min_max"},
        "combination": {"technique": "arithmetic_mean", "parameters": {"weights": [0.3, 0.7]}}}}]})

def hybrid_search(question: str, tenant: str, k: int = 5):
    f = {"term": {"tenant_id": tenant}}
    body = {"size": k, "_source": ["text"], "query": {"hybrid": {"queries": [
        {"bool": {"must": {"match": {"text": question}}, "filter": f}},
        {"knn": {"embedding": {"vector": embed(question), "k": k, "filter": f}}}]}}}
    res = client.search(index=INDEX, body=body, params={"search_pipeline": "hybrid-pipe"})
    return [h["_source"]["text"] for h in res["hits"]["hits"]]
```

Check that your collection/domain version supports the hybrid query and pipeline features you use.

### FastAPI

Create the OpenSearch client once at startup; expose `/search` and `/ask`; derive `tenant` from the auth dependency; set timeouts; return scores for debugging in non-prod only.

### LangChain

```python
from langchain_aws import BedrockEmbeddings
from langchain_community.vectorstores import OpenSearchVectorSearch

emb = BedrockEmbeddings(model_id="amazon.titan-embed-text-v2:0", region_name=REGION)
vs = OpenSearchVectorSearch(opensearch_url=f"https://{HOST}", index_name=INDEX, embedding_function=emb,
                            http_auth=auth, use_ssl=True, verify_certs=True,
                            connection_class=RequestsHttpConnection, engine="faiss",
                            vector_field="embedding", text_field="text")
docs = vs.similarity_search("upload error", k=3, efficient_filter={"term": {"tenant_id": "t1"}})
```

(Parameter names vary across `langchain-community` versions; check the docstring.)

### LangGraph

Use hybrid search as a retrieval node; add a grading node and, if grades are low, a query-rewrite node that retries with different keywords.

### Bedrock Knowledge Bases

Point a KB at an OpenSearch Serverless or managed index (field mapping for vector, text, metadata) to get managed ingestion while keeping OpenSearch for custom queries.

---

## PART F: Practical Implementation

> **BILLABLE:** OpenSearch Serverless bills OCU-hours and storage. **Classic** collections bill a minimum capacity every hour even when idle; **NextGen** collections scale compute to zero after ~10 idle minutes but still bill storage. A managed domain bills instance hours continuously (a small dev domain may be Free Tier-eligible on some instance types; check). **Delete the collection and its policies after the lab.**

### 1. Prerequisites

SSO profile; Titan embeddings access; Python packages `opensearch-py`, `boto3`.

### 2. Console steps (Serverless)

1. OpenSearch Service > **Serverless > Collections > Create collection**.
2. Type: **Vector search**. Use **Express Create** for the quickest start (policies can be added later) or standard create to set encryption, network and data access policies.
3. Data access policy: grant your SSO role (and later app roles) `aoss:*Index` and `aoss:*Document` permissions on the collection's indexes.
4. Note the collection endpoint.
5. Run the Python code above to create the index, index sample chunks and search.
6. Open **Dashboards** (if enabled) or use the API to inspect the index.

### 3. CLI

```powershell
aws opensearchserverless list-collections --profile learn --region ap-south-1
aws opensearchserverless batch-get-collection --names my-vectors --profile learn --region ap-south-1 `
  --query "collectionDetails[0].collectionEndpoint"
aws opensearchserverless list-access-policies --type data --profile learn --region ap-south-1
```

### 4. Project structure

```
opensearch-lab/
├── os_client.py         # signed client factory
├── create_index.py      # versioned mapping (docs-v1) + alias docs-current
├── ingest.py            # chunk, embed, bulk
├── search.py            # vector, keyword, hybrid; compare results
└── eval_retrieval.py    # recall@5 on labelled questions
```

### 5. IAM / data access

- IAM: `aoss:APIAccessAll` on the collection ARN for principals that call the data plane, plus management actions for admins.
- Data access policy (resource-based, inside OpenSearch Serverless): which principals can do which index/document operations. Both are required.

### 6. Network

Public network policy for the lab; in production use VPC endpoints (`aoss` interface endpoint) and restrict network policies to them. Managed domains: VPC-only domains with security groups.

### 7. Security best practices

Separate roles for ingest (write) and query (read); tenant filters from verified identity (or index per tenant for strict isolation); KMS customer managed keys for regulated data; fine-grained access control on managed domains; audit logs.

### 8. Common errors

| Error | Cause | Fix |
|---|---|---|
| 403 `security_exception` | Missing data access policy or IAM `aoss:APIAccessAll` | Add both |
| 403 on signing | Wrong service name (`es` vs `aoss`) or Region | Use `aoss` for Serverless |
| `mapper_parsing_exception` dimension | Vector length ≠ mapping dimension | Match model dims |
| Search returns fewer than k with filters | Post-filtering | Put filter inside `knn` clause |
| New docs not found immediately | Refresh interval / eventual consistency | Wait or refresh (managed); design for delay |
| 429 Too Many Requests | Indexing/search capacity limits | Backoff, batch, raise max OCU |

### 9. Debugging

Use `_explain` / profile API on managed domains; compare vector-only vs keyword-only vs hybrid results for a test set; check OCU metrics and search latency in CloudWatch.

### 10. Cost

NextGen Serverless for spiky workloads; managed domains with reserved instances for steady large workloads; quantisation or disk mode for memory; smaller dims; delete idle collections; set max OCU limits.

### 11. Cleanup

Delete in this order: the index, the collection, the policies for data access, network and encryption (and the collection group for NextGen), and the VPC endpoints if you created any.

### Development vs production

| Dev | Prod |
|---|---|
| Express Create, public | VPC endpoints, KMS, strict data access policies |
| Single index | Versioned indexes + aliases |
| Default HNSW params | Tuned on recall/latency benchmarks |
| Manual tests | Retrieval evaluation in CI; dashboards and alarms |

---

## PART G: Interview Preparation

**Question 1: How does vector search work in OpenSearch?**

**Answer:**
You create an index with `index.knn` enabled and a `knn_vector` field whose dimension matches the embedding model, choosing a method (usually HNSW), engine (Faiss or Lucene) and space type (cosine, L2 or inner product). Documents are indexed with their text, metadata and embedding, and the engine builds an approximate nearest neighbour graph. At query time you embed the question and send a `knn` query with the vector and k, optionally with a filter, and OpenSearch returns the closest documents by the chosen distance. It can be combined with BM25 keyword queries in a hybrid query, using a search pipeline to normalise and combine scores.

**Why:**
Core knowledge for the most common AWS vector store.

**Real-world example:**
A support search over 40 million chunks using Faiss HNSW with tenant filters and hybrid scoring.

**Possible follow-up question:**
What do `m`, `ef_construction` and `ef_search` control?

**Follow-up answer:**
`m` is the number of graph links per node (recall vs memory), `ef_construction` the candidate list size while building (graph quality vs indexing speed), and `ef_search` the candidate list size while querying (recall vs latency). Tune them on a benchmark of your own queries.

---

**Question 2: Why use hybrid search, and how do you combine keyword and vector scores?**

**Answer:**
Vector search captures meaning but can miss exact tokens like error codes, product SKUs or names, while BM25 is precise on exact terms but misses paraphrases. Hybrid search runs both and merges results. Because BM25 scores are unbounded and vector scores are on a different scale, you normalise each sub-query's scores (for example min-max) and combine them with weights (for example 0.3 keyword, 0.7 vector) using a search pipeline normalisation processor, or use reciprocal rank fusion, which combines by rank. Weights are tuned on an evaluation set.

**Why:**
Hybrid search is a standard production RAG improvement.

**Real-world example:**
Adding BM25 raised recall@5 for queries containing error codes from 58% to 91%.

**Possible follow-up question:**
When would RRF be better than score normalisation?

**Follow-up answer:**
When score distributions are unstable or not comparable across queries; RRF only uses rank positions, so it's robust and needs little tuning, though weighted normalisation can perform better when carefully tuned.

---

**Question 3: OpenSearch Serverless or a managed domain for a vector workload?**

**Answer:**
Serverless removes capacity planning and suits spiky or unpredictable traffic, quick starts, and Bedrock Knowledge Bases. The NextGen architecture decouples compute and storage, autoscales in seconds and scales compute to zero when idle, while Classic collections bill a minimum capacity. Managed domains give full control: instance types, shard layout, plugins like ML Commons, quantisation and disk-based modes, and can be cheaper for large steady workloads with reserved instances. I'd choose Serverless for variable or moderate workloads and a managed domain for very large, steady, highly tuned workloads or when needing features Serverless doesn't support.

**Why:**
Tests cost and operations judgement.

**Real-world example:**
A team moved a dev/test KB fleet to NextGen collections to stop paying for idle capacity overnight.

**Possible follow-up question:**
What's a cold-start consideration with scale-to-zero?

**Follow-up answer:**
After about 10 idle minutes compute is released; the next request is queued while capacity returns (roughly 10 seconds). Warm the collection with a lightweight query before known traffic spikes.

---

**Question 4: How do you implement multi-tenant isolation in an OpenSearch vector index?**

**Answer:**
Options: a shared index with a `tenant_id` keyword field and a mandatory filter on every query (efficient filtering inside the k-NN clause), built server-side from verified identity; an index (or collection) per tenant for stronger isolation and easier deletion; or a hybrid with large tenants on dedicated indexes. Access control via data access policies or fine-grained access control can restrict which roles access which indexes, and document-level security on managed domains can enforce tenant filters in the engine. Testing must verify no query path omits the filter.

**Why:**
Multi-tenancy is a frequent SaaS AI interview scenario.

**Real-world example:**
800 small tenants on a shared index with filters; three enterprise tenants with dedicated indexes and customer managed keys.

**Possible follow-up question:**
What's the downside of an index per tenant?

**Follow-up answer:**
Operational overhead and resource usage grow with tenant count (many small indexes and shards, mapping changes applied everywhere), so it suits fewer, larger tenants.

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

---

**Practise:** [the exercises for Topic 5](exercises/tasks.md) cover all the sub-topics of Vector databases and RAG on AWS.

**Previous:** [21: Model Evaluation and Fine-tuning](../topic_04_bedrock/21_model_evaluation_finetuning.md) · **Next:** [23: Aurora PostgreSQL and pgvector](23_aurora_pgvector.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2012_aws/topic_05_vector_databases_and_rag/22_opensearch_vector_engine.md)*
