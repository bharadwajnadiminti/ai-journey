# 11: Advanced RAG

**[Topic 3: RAG in production](../README.md#topic-3-rag-in-production)** · **Sub-topic 11 of 11** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [10: Permissions, updates and deletion](10_permission_aware_rag.md) · **Next:** [Why evals, and error analysis (Evals and observability)](../../08_evals_and_observability/topic_01_measuring_quality/01_why_evals.md)

---

## Overview

Once the basics are right, there are cases that ordinary RAG can't solve: questions about connections between many documents, numbers from tables, pages full of diagrams, or questions that need several searches. This sub-topic shows the most important extensions, what they cost, and how you decide whether you need them.

**After this sub-topic you can**

- improve chunks with an automatically written context
- explain when a knowledge graph helps
- let an agent search by itself
- answer questions about numbers with text-to-SQL
- search in pages as images
- choose the right extension for a kind of mistake

**Why an AI Engineer needs it:** there's a new method with an impressive name every week. Most projects don't need any of them. You should know them well enough to say no with good reasons, and yes in the right case.

## 1. First the basics

Before any extension: are these done? Clean text, chunks by structure with headings, hybrid search, reranking, completed follow-up questions, an evaluation. In most projects, this is worth more than everything that follows here.

Then choose by the **kind of mistake**:

| What goes wrong | Extension |
|---|---|
| Chunks aren't understandable on their own | Contextual retrieval |
| "What are the main topics in all the reports?" | GraphRAG, or summaries |
| "Which suppliers of A also supply B?" | Knowledge graph |
| Questions that need several searches | Agentic RAG |
| Sums, averages, comparisons | Text-to-SQL |
| Diagrams, forms, slides | Search in images of pages |

## 2. Contextual retrieval

A chunk from a financial report says: "Revenue rose by 3 percent compared with the previous quarter." Which company, which quarter? Before embedding, a small model writes one or two sentences of context for each chunk:

```python
CONTEXT_PROMPT = """<document>
{document}
</document>

Here is a passage from it:
<passage>
{passage}
</passage>

Write one or two sentences that say where this passage belongs in the document, so that it can be found
by a search. Name the subject, period and product if they're known. Answer only with these sentences."""

def contextualise(document: str, passages: list[str], small_model) -> list[str]:
    return [f"{small_model(CONTEXT_PROMPT.format(document=document, passage=p))}\n\n{p}" for p in passages]

fake = lambda prompt: "From the quarterly report of Acme Ltd, second quarter 2026, section Revenue."
print(contextualise("...", ["Revenue rose by 3 percent compared with the previous quarter."], fake)[0])
```

```text
From the quarterly report of Acme Ltd, second quarter 2026, section Revenue.

Revenue rose by 3 percent compared with the previous quarter.
```

The whole document is sent with each passage. That sounds expensive, but with prompt caching and a small model, it's affordable, because the document is always the same beginning ([Caching and model routing](../../06_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md)). Anthropic reported in the article that made the method known that the number of failed searches fell by about half together with BM25, and by two thirds with a reranker in addition.

If your documents have good headings, the title and the section in the chunk are often enough, and cost nothing.

```text
chunk alone            "Revenue rose by 3 percent compared with the previous quarter."
                        which company? which quarter?

chunk with context     "From the report of Acme for the 2nd quarter of 2026: "
                       "Revenue rose by 3 percent compared with the previous quarter."
                        |--- both parts are embedded and searched ---|
```

**How to read this diagram**

The upper part shows a passage as it was cut out of a report, and the lower part shows the same passage with a sentence in front of it.

1. **The chunk alone:** "Revenue rose by 3 percent." In the report, the company and the quarter stood on page 1. When it was cut, this got lost. If somebody asks "How did Acme do in the 2nd quarter?", the passage isn't found, because neither word appears in it.
2. **With context:** a small model has seen the whole document and has written one sentence about where the passage comes from. This sentence is stored **together** with the passage, both for the vectors and for the word search.

It's done once per passage while indexing. Because the same document is sent along each time, prompt caching makes it affordable.

## 3. GraphRAG

Some questions concern **relationships**, or **everything at once**:

- "Which projects does the team that also looks after the payment system work on?" The answer is spread over several documents.
- "What are the most common complaints in 5,000 interviews?" No single chunk contains it.

**GraphRAG** uses a model to extract things and their relationships from the texts, and builds a graph from them:

```mermaid
flowchart LR
    A["Asha"] -->|"leads"| T["Team Payments"]
    T -->|"looks after"| S["Payment system"]
    T -->|"works on"| P["Project Falcon"]
    P -->|"uses"| V["Supplier Globex"]
```

**How to read this diagram**

Each box is a thing or a person, and each arrow is a relationship. Together, they form a graph.

Take the question: "Which supplier is affected if Asha leaves the company?" Follow the arrows:

1. **Asha leads** the team Payments.
2. **The team works on** Project Falcon.
3. **The project uses** the supplier Globex.

The answer is Globex. But there's no single document in which "Asha" and "Globex" appear together. A normal vector search would therefore not find it. The answer only comes from three pieces of information from three places.

That's the strength of a graph. The price is high: a model has to read all the documents, find the relationships and keep them up to date. So it's only worth it if your users really ask questions like this.

```python
from collections import defaultdict, deque

TRIPLES = [("Asha", "leads", "Team Payments"), ("Team Payments", "looks after", "Payment system"),
           ("Team Payments", "works on", "Project Falcon"), ("Project Falcon", "uses", "Globex"),
           ("Ben", "leads", "Team Search")]
graph = defaultdict(list)
for a, relation, b in TRIPLES:
    graph[a].append((relation, b))
    graph[b].append((f"(reverse) {relation}", a))

def path(start: str, goal: str) -> list[str]:
    queue, seen = deque([(start, [start])]), {start}
    while queue:
        node, steps = queue.popleft()
        if node == goal:
            return steps
        for relation, neighbour in graph[node]:
            if neighbour not in seen:
                seen.add(neighbour)
                queue.append((neighbour, steps + [relation, neighbour]))
    return []

print(" ".join(path("Payment system", "Globex")))
# Payment system (reverse) looks after Team Payments works on Project Falcon uses Globex
```

For overview questions, groups of closely connected things are formed and summarised beforehand. The question is then answered from these summaries.

The price is high: a call to a model for each chunk when building, wrong or duplicate things ("Acme", "Acme Ltd", "ACME"), and a graph that has to be maintained with every change. Before you do this, check two simpler ways. Do the relationships already exist in a database? Then query those. Is it only about an overview? Then summarise each document once, and then the summaries.

## 4. Agentic RAG

Instead of searching once, the model gets the search as a tool and decides itself: search, read, search again with better words, read the whole document, answer.

```python
def agentic_search(question: str, decide, tools: dict, max_steps: int = 6) -> dict:
    notes, steps = [], []
    for _ in range(max_steps):
        action, argument = decide(question, notes)
        steps.append(f"{action}({argument})")
        if action == "answer":
            return {"answer": argument, "steps": steps}
        notes.append((action, argument, tools[action](argument)))
    return {"answer": "I couldn't find it.", "steps": steps}

LIBRARY = {"travel policy": "Exceptions are approved by the owner of the policy.", "owner of the travel policy": "Owner: Meera Krishnan, Finance."}
tools = {"search": lambda q: LIBRARY.get(q, "nothing found")}

def scripted(question, notes):                       # plays the decisions of a model
    if not notes:
        return "search", "travel policy"
    if len(notes) == 1:
        return "search", "owner of the travel policy"
    return "answer", "Meera Krishnan from Finance approves exceptions."

print(agentic_search("Who approves an exception to the travel policy?", scripted, tools))
```

```text
{'answer': 'Meera Krishnan from Finance approves exceptions.', 'steps': ['search(travel policy)', 'search(owner of the travel policy)', 'answer(Meera Krishnan from Finance approves exceptions.)']}
```

The second search was only possible because the first had delivered the clue "owner". A single search can't do this.

Good tools for such an agent: search by meaning, search for exact words, open a document completely, list documents by filter. For code and well-ordered folders, agents today often work entirely without vectors: they look at the list of files, search for words and read. That's how coding agents work ([Working with coding agents](../../02_git_and_command_line/topic_03_working_like_a_team/08_coding_agents.md)).

In return, it takes 10 to 60 seconds instead of 3, costs several times as much, and runs differently each time. That's why many systems separate: simple questions through the fixed way, and difficult ones through the agent.

## 5. Text-to-SQL

"How many contracts end in June, and how much are they worth?" is a question for a database. The model writes the query, your code checks it and runs it:

```python
import re
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""CREATE TABLE contracts (id INTEGER, customer TEXT, ends_on TEXT, value_eur INTEGER);
INSERT INTO contracts VALUES (1,'Acme','2026-06-30',12000),(2,'Globex','2026-06-15',8000),(3,'Initech','2027-01-31',5000);""")

SCHEMA = """Table contracts: one row per contract
  id INTEGER, customer TEXT, ends_on TEXT (YYYY-MM-DD), value_eur INTEGER (yearly value in euros)
Example: How much is the contract with Acme worth? -> SELECT value_eur FROM contracts WHERE customer = 'Acme'"""

def check_sql(sql: str, tables: set[str]) -> str | None:
    text = sql.strip().rstrip(";")
    if ";" in text or not re.match(r"(?i)^\s*(select|with)\b", text):
        return "only a single SELECT is allowed"
    if re.search(r"(?i)\b(insert|update|delete|drop|alter|attach|pragma|create)\b", text):
        return "only reading is allowed"
    used = {t.lower() for t in re.findall(r"(?i)\b(?:from|join)\s+([a-z_]+)", text)}
    return f"unknown tables: {sorted(used - tables)}" if used - tables else None

def run_query(sql: str, limit: int = 100) -> dict:
    if problem := check_sql(sql, {"contracts"}):
        return {"error": problem}
    try:
        cursor = db.execute(f"SELECT * FROM ({sql.strip().rstrip(';')}) LIMIT {limit}")
        return {"columns": [c[0] for c in cursor.description], "rows": cursor.fetchall()}
    except sqlite3.Error as error:
        return {"error": str(error)}                 # goes back to the model for a second attempt

print(run_query("SELECT count(*) AS n, sum(value_eur) AS total FROM contracts WHERE ends_on LIKE '2026-06%'"))
print(run_query("DROP TABLE contracts"))
# {'columns': ['n', 'total'], 'rows': [(2, 20000)]}
# {'error': 'only a single SELECT is allowed'}
```

The check in the code is only the second line of defence. The first is the **database user**: it may only read, only certain views, with a time limit and with row-level security for the customer ([Separating customers](../../10_auth_and_ai_security/topic_02_authorization/07_multi_tenant_isolation.md)). No text check finds everything.

What decides the quality: not the model, but the description. What does the column `st_cd` mean? When does a contract count as active? Is the value per month or per year? Give clear names in views, examples of questions with the right query, and definitions of the terms. And always show the user how the number came about: "2 contracts with an end date in June 2026".

For the most important numbers, there's an even safer way: finished functions with parameters (`contracts_ending(month)`), and the model only chooses. It can't write a wrong join then.

## 6. Pages as images

Slides, brochures and forms lose their meaning when only the text is extracted. Newer models, such as those in the **ColPali** family, embed the **image** of a page, with many vectors per page. The question is compared with all of them (**late interaction**), and the page found goes to a multimodal model as an image.

```python
def late_interaction(question_vectors: list[list[float]], page_vectors: list[list[float]]) -> float:
    """For each word of the question, the best fitting place on the page; then add up."""
    return round(sum(max(sum(a * b for a, b in zip(q, p)) for p in page_vectors) for q in question_vectors), 2)

question = [[1, 0], [0, 1]]                        # two words
print(late_interaction(question, [[0.9, 0.1], [0.2, 0.8]]), late_interaction(question, [[0.9, 0.1], [0.8, 0.1]]))
# 1.7 1.0
```

The first page has a fitting place for both words, and the second only for one. In return, you store hundreds of vectors per page instead of one. So this is for documents in which the layout really carries the meaning. The cheaper alternative: have a model describe each page once in words, and embed this description.

## 7. How you decide

```mermaid
flowchart TD
    A["30 wrong answers,<br/>sorted by cause"] --> B{"One cause with<br/>more than 20 percent?"}
    B -->|"no"| C["Work on the basics"]
    B -->|"yes"| D["The simplest measure<br/>against exactly this"]
    D --> E["Measure: quality,<br/>time, cost"]
    E -->|"clearly better"| F["Keep it"]
    E -->|"hardly"| G["Remove it again"]
```

**How to read this diagram**

This is how you decide whether a new technique is worth it. Start at the top.

1. **Take 30 wrong answers** and write down the cause of each one: not found, badly cut, overlooked by the model.
2. **Is there one cause that's behind more than 20 percent?** If not, work on the basics, because no single technique will help much.
3. **If there is:** take the simplest measure against exactly this cause.
4. **Measure** the quality, the time and the cost, before and after.
5. **Clearly better:** keep it.
6. **Hardly any difference:** remove it again.

The last arrow is the most important one. Every technique that stays in the system has to be maintained. If it hardly brings anything, it goes, even if it was a lot of work.

## How an AI Engineer uses this

An energy company wants an assistant for reports, contracts and statistics. The first idea of the customer: "We've read that you need GraphRAG for that." You collect 80 questions and sort them:

| Kind | Share | Solution |
|---|---|---|
| Something is in one document | 58 % | Hybrid search with a reranker |
| Numbers from tables and systems | 24 % | Text-to-SQL on three views |
| Comparison of several documents | 11 % | Dividing the question |
| Several steps | 5 % | Agent with search |
| Overview of everything | 2 % | Monthly summaries |

No question needs a graph. You show the customer the table. Instead of a knowledge graph with an uncertain benefit, you first build the first two rows. They cover 82 percent.

## Common mistakes

- Beginning with the most exciting technique instead of the most common mistake.
- Building a graph although the relationships are already in a database.
- Text-to-SQL with a user that may write.
- An agent for every question.
- Several extensions at once. Nobody knows then which one helps.
- Not removing what doesn't bring anything.

## Interview questions with answers

**Question 1: When would you use GraphRAG?**

**Answer:** If many questions are about relationships over several documents, or about an overview of a large collection, and the relationships don't exist in a structured form anywhere. Before that, I check cheaper ways: existing databases, dividing the question, summaries. A graph costs a lot to build and has to be maintained, and duplicate entities are a constant problem. I'd want proof from my own questions that it brings more than a good hybrid search.

**Why it matters:** The interviewer checks whether you choose technology by the problem.

**Real example:** For investigations of company networks, where the relationships were the actual question, a graph was right. For a staff handbook, it would have been wasted effort.

**Follow-up:** How do you solve the problem of duplicate entities? **Answer:** With a list of known names and spellings, similarity with a check by rules, and with a person for the important ones. Without this, the graph falls apart.

---

**Question 2: How do you make text-to-SQL safe and reliable?**

**Answer:** Safe: a database user of its own with only read rights on selected views, row-level security, a time limit and a row limit. In addition, a check that it's a single SELECT. Reliable: understandable views, a description of the columns and terms, 20 to 50 examples of questions with queries, of which I add the most similar ones, and an attempt to correct it with the error message. I show the user how it was calculated. I measure whether the **results** agree with a reference, not whether the SQL text is the same.

**Why it matters:** It's a very popular request in companies, and a dangerous one without these measures.

**Real example:** "Revenue in May" had three definitions in the company. The problem wasn't the SQL. After the view `revenue_official` had been created, the results were right.

**Follow-up:** What do you do with questions that need both a number and a document? **Answer:** An agent or a router with both tools. The number comes from the database, the explanation from the documents, and the answer names both sources.

### More questions, short answers

1. **What's contextual retrieval?** Writing a short context for each chunk before embedding.
2. **What distinguishes agentic RAG?** The model decides itself how often and for what it searches.
3. **What's late interaction?** Many vectors per document. For each part of the question, the best fitting one counts.
4. **When do you remove an extension?** When the measurement shows no clear gain.

## Quick revision

- Basics first, then the most frequent mistake, then the simplest measure.
- Contextual retrieval: chunks that are understandable alone.
- Graph: relationships and overview, expensive.
- Agent: several searches, slower.
- SQL: numbers. Safety through the database user.
- Images: when the layout carries the meaning.

## Quick self-check

1. "What's the average duration of our support cases?" Which way?
2. Your agent answers simple questions in 25 seconds. What do you change?
3. Why isn't a check of the SQL text with regular expressions enough?

<details>
<summary>Answers</summary>

1. Text-to-SQL, or a finished function. A document search can't calculate an average.
2. A router beforehand: simple questions go through the fixed sequence, and only difficult ones to the agent.
3. There are always ways around a text check. Only the rights of the database user are a reliable limit.

</details>

## Resources

- [Anthropic: contextual retrieval](https://www.anthropic.com/engineering/contextual-retrieval): method and numbers
- [Microsoft: GraphRAG](https://microsoft.github.io/graphrag/): the best-known implementation
- [ColPali paper](https://arxiv.org/abs/2407.01449): searching in images of pages

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of RAG in production.

**Previous:** [10: Permissions, updates and deletion](10_permission_aware_rag.md) · **Next:** [Why evals, and error analysis (Evals and observability)](../../08_evals_and_observability/topic_01_measuring_quality/01_why_evals.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2007_rag/topic_03_production_rag/11_advanced_rag.md)*
