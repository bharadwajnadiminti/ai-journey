# 3: Loading and chunking documents

**[Topic 1: Search with meaning](../README.md#topic-1-search-with-meaning)** · **Sub-topic 3 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [2: Embeddings](02_embeddings.md) · **Next:** [4: Vector databases](04_vector_databases.md)

---

## Overview

Before documents can be searched, they're read and divided into pieces, the **chunks**. This sounds like a side issue and is often what decides the quality. If a table was read as a jumble of numbers, or a rule was cut off in the middle, no embedding model and no language model can repair it.

**After this sub-topic you can**

- read documents while keeping their structure
- divide text by headings and paragraphs
- choose the size and overlap of the chunks with reasons
- treat tables, code and lists correctly
- give each chunk the metadata that you'll need later

**Why an AI Engineer needs it:** if you look at 20 bad search results, half of them are often due to the chunks. It's also the most rewarding part: a few hours of work on it can bring more than any change of model.

## 1. Reading: what comes out?

| Source | Tool | Pay attention to |
|---|---|---|
| Markdown, text | Read directly | The headings are already there. Ideal |
| HTML | `trafilatura`, BeautifulSoup | Remove menus, footers, cookie notices |
| Word | `python-docx`, Docling | Use the heading styles |
| PDF | `pypdf`, `pymupdf`, Docling | Columns, tables, headers, scans ([Images, PDFs and audio](../../06_llm_engineering/topic_03_llm_applications/10_multimodal_input.md)) |
| Confluence, SharePoint | Their API | Rights and change dates come along |

The most important habit: **look at the result.** Print the extracted text of ten documents and read it. You'll find headers that appear on each page, words with hyphens in the middle, and columns that have been mixed line by line.

```python
import re
from collections import Counter

def clean_pages(pages: list[str]) -> str:
    """Removes lines that appear on most pages (headers, footers) and joins divided words."""
    counts = Counter(line.strip() for page in pages for line in set(page.splitlines()) if line.strip())
    repeated = {line for line, n in counts.items() if len(pages) > 2 and n >= len(pages) * 0.6}
    kept = []
    for page in pages:
        lines = [l for l in page.splitlines() if l.strip() not in repeated and not re.fullmatch(r"\s*(Page )?\d+\s*", l)]
        kept.append("\n".join(lines))
    text = "\n".join(kept)
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)          # employ-\nees -> employees
    return re.sub(r"\n{3,}", "\n\n", text).strip()

pages = ["Acme Handbook\nEvery employ-\nee gets 24 days.\nPage 1", "Acme Handbook\nCarry over until March.\nPage 2",
         "Acme Handbook\nAsk HR for exceptions.\nPage 3"]
print(clean_pages(pages))
```

```text
Every employee gets 24 days.
Carry over until March.
Ask HR for exceptions.
```

## 2. Why divide at all?

- One vector for 30 pages describes nothing exactly ([2: Embeddings](02_embeddings.md)).
- You want to put the fitting passage into the prompt, and not the whole document.
- The source should be exact: "section 4.2" and not "the handbook".

But dividing destroys connections. "This doesn't apply to interns" is worthless if nobody knows what "this" is. So every chunk should pass this test: **would a person understand it if they found it alone on a sheet of paper?**

## 3. The simplest way, and its problem

```python
def fixed_size(text: str, size: int = 80, overlap: int = 20) -> list[str]:
    return [text[i:i + size] for i in range(0, max(1, len(text) - overlap), size - overlap)]

TEXT = "Employees get 24 days of leave. This doesn't apply to interns, who get 12 days. Unused days expire on 31 March."
for piece in fixed_size(TEXT):
    print(repr(piece))
```

```text
"Employees get 24 days of leave. This doesn't apply to interns, who get 12 days. "
's, who get 12 days. Unused days expire on 31 March.'
```

A fixed number of characters cuts through sentences and words. The **overlap** softens this a little: the end of one chunk is repeated at the beginning of the next. It's a makeshift solution that's good enough for running text without structure. As soon as documents have headings, there's something better.

**With and without overlap:**

```text
without    [ Employees get 24 da ][ ys of leave per year ]        the fact is torn apart

with       [ Employees get 24 days of ]
                       [ 24 days of leave per year ]               complete in the second chunk
                         |--overlap--|
```

**How to read this diagram**

The same sentence is cut in two ways. Each pair of square brackets is a chunk.

1. **Without overlap:** the cut goes right through the word "days". The first chunk contains the number but not the unit, and the second only the rest. If somebody asks how many days of leave there are, neither of the two is a good answer.
2. **With overlap:** the second chunk begins a bit further back and repeats the end of the first one. So the fact "24 days of leave per year" is complete in the second one.

The overlap is a kind of insurance: whatever is cut at one place is whole in the neighbouring chunk. Around 10 to 20 percent is common. More would mean that you store and search nearly the same thing several times.

It's even better not to cut in the middle of a sentence at all. The next sections show how.

## 4. Dividing by structure

Authors have already divided their documents: into sections. Use this:

```python
from dataclasses import dataclass, field

@dataclass
class Chunk:
    text: str
    path: list[str] = field(default_factory=list)      # the headings above it

def split_markdown(text: str) -> list[Chunk]:
    chunks, path, lines = [], [], []

    def close():
        body = "\n".join(lines).strip()
        if body:
            chunks.append(Chunk(body, [h for _, h in path]))
        lines.clear()

    in_code = False
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        match = re.match(r"(#{1,6}) (.+)", line) if not in_code else None
        if match:
            close()
            level = len(match[1])
            path[:] = [(l, h) for l, h in path if l < level] + [(level, match[2].strip())]
        else:
            lines.append(line)
    close()
    return chunks

DOC = """# Leave policy
Applies to all locations.
## Annual leave
Every employee gets 24 days.
### Interns
Interns get 12 days.
## Special leave
2 days for a wedding."""

for c in split_markdown(DOC):
    print(" > ".join(c.path), "|", c.text)
```

```text
Leave policy | Applies to all locations.
Leave policy > Annual leave | Every employee gets 24 days.
Leave policy > Annual leave > Interns | Interns get 12 days.
Leave policy > Special leave | 2 days for a wedding.
```

Now add two rules: sections that are too long are divided at paragraphs, and those that are too short are joined with their neighbour, if they belong to the same heading.

```python
def count_tokens(text: str) -> int:
    return max(1, len(text) // 4)

def split_long(chunk: Chunk, maximum: int) -> list[Chunk]:
    if count_tokens(chunk.text) <= maximum:
        return [chunk]
    result, current = [], ""
    for paragraph in re.split(r"\n\s*\n", chunk.text):
        if current and count_tokens(current + paragraph) > maximum:
            result.append(Chunk(current.strip(), chunk.path))
            current = ""
        current += paragraph + "\n\n"
    if current.strip():
        result.append(Chunk(current.strip(), chunk.path))
    return result

long_one = Chunk("\n\n".join(f"Paragraph {n}. " + "word " * 60 for n in range(1, 6)), ["Policy"])
print([count_tokens(c.text) for c in split_long(long_one, maximum=170)])       # [156, 156, 78]
```

Libraries offer this ready-made, for example `RecursiveCharacterTextSplitter` and `MarkdownHeaderTextSplitter` in LangChain. The first tries to divide at paragraphs, then at lines, then at sentences, and only as a last resort in the middle. This is a good standard for text without headings.

## 5. The context belongs to it

The chunk "Interns get 12 days." alone is ambiguous. So embed it **with its headings**:

```python
def text_for_embedding(chunk: Chunk, title: str) -> str:
    return f"{title}\n{' > '.join(chunk.path)}\n\n{chunk.text}"

print(text_for_embedding(split_markdown(DOC)[2], "HR handbook 2026"))
```

```text
HR handbook 2026
Leave policy > Annual leave > Interns

Interns get 12 days.
```

This costs a few tokens and is one of the most effective improvements of all. For documents without good headings, you can have a small model write a sentence for each chunk about where it belongs: "This passage is from the travel policy 2026 and concerns trips abroad." This is called **contextual retrieval** ([11: Advanced RAG](../topic_03_production_rag/11_advanced_rag.md)).

## 6. How large?

| Size | Good for | Problem |
|---|---|---|
| 50 to 150 tokens | Questions and answers, definitions | Context is missing |
| 200 to 500 tokens | Rules, manuals, articles: **a good start** | |
| 800 to 1,500 tokens | Continuous explanations, reports | Vector vague, few fit in the prompt |

Then try it out: two or three sizes, the same questions, recall@k. Don't spend weeks on it. The structure matters more than whether it's 300 or 400.

### Search small, read large

You can have both: search with small, exact pieces, and give the model the larger section around them. This is called **parent and child chunks**:

```mermaid
flowchart TD
    P["Section (parent): 900 tokens<br/>goes into the prompt"] --> C1["child 1: 150 tokens<br/>is searched"]
    P --> C2["child 2"]
    P --> C3["child 3"]
    Q["Question"] -->|"finds"| C2
    C2 -->|"delivers"| P
```

**How to read this diagram**

At the top is a long section, the parent. Below it are three short pieces of it, the children.

1. **Only the children are searched.** They're short and contain one thought each, so their vectors are precise.
2. **The question finds child 2.**
3. **Child 2 knows its parent.** So it isn't the 150 tokens that go into the prompt, but the whole section with 900.

This solves a real contradiction: for searching, small pieces are better, and for answering, large ones are better. In a short piece, the sentence before it is often missing, for example "This doesn't apply to interns".

If two children of the same parent are found, put the parent into the prompt only once. This is easily forgotten, and then you pay twice for the same text.

```python
def parents_of(hits: list[dict], limit: int) -> list[str]:
    seen = []
    for hit in hits:                                 # sorted by similarity
        if hit["parent"] not in seen:
            seen.append(hit["parent"])
    return seen[:limit]

hits = [{"id": "c2", "parent": "s1"}, {"id": "c3", "parent": "s1"}, {"id": "c9", "parent": "s4"}]
print(parents_of(hits, limit=2))                     # ['s1', 's4']
```

## 7. Special cases

**Tables.** Never cut through a row, and repeat the column headings in every piece. For searching, it helps to additionally turn rows into sentences: "Country: India, daily allowance: 45 euros, hotel: at most 120 euros." If people ask for sums or comparisons, a table belongs in a database.

```python
def table_to_sentences(rows: list[dict], title: str) -> list[str]:
    return [f"{title}: " + ", ".join(f"{k}: {v}" for k, v in row.items()) for row in rows]

print(table_to_sentences([{"country": "India", "daily allowance": "45 EUR"}], "Travel costs"))
# ['Travel costs: country: India, daily allowance: 45 EUR']
```

**Code.** Divide by functions and classes, not by lines. The file name and the class belong in it.

**Questions and answers.** One pair, one chunk. Never separate the question and the answer.

**Contracts.** By clause, with the number. Definitions at the beginning ("'Customer' means ...") are needed everywhere. Add them to the prompt separately.

**Emails and chats.** Not by message but by topic or thread. "Yes, let's do it like that" says nothing on its own.

**Slides.** One slide, one chunk, with the title. Diagrams as an image to a model that describes them.

## 8. Metadata

Decide at the beginning what's stored with each chunk. Adding it later means processing everything again:

```python
import hashlib

def record(chunk: Chunk, doc: dict, position: int) -> dict:
    return {
        "id": f"{doc['id']}#{position}",
        "document_id": doc["id"],
        "title": doc["title"],
        "section": " > ".join(chunk.path),
        "position": position,
        "url": doc["url"],
        "language": doc["language"],
        "updated_at": doc["updated_at"],
        "allowed_groups": doc["allowed_groups"],
        "content_hash": hashlib.sha256(chunk.text.encode()).hexdigest()[:16],
        "text": chunk.text,
    }

doc = {"id": "hr-7", "title": "Leave policy", "url": "https://intranet/hr-7", "language": "en",
       "updated_at": "2026-05-01", "allowed_groups": ["all"]}
print(record(split_markdown(DOC)[1], doc, 1)["section"])       # Leave policy > Annual leave
```

You need each of these: the document ID for deleting, the title and URL for the source, the date for newer versions, the groups for access rights ([10: Permissions, updates and deletion](../topic_03_production_rag/10_permission_aware_rag.md)), the hash so that you only embed again what's changed, and the position for fetching the neighbouring chunks.

## How an AI Engineer uses this

A RAG system for technical manuals finds the right place for only 62 percent of the questions. You print the ten worst cases:

- 4 times: the chunk contains the instruction "Turn the screw to the right until it clicks", but not **for which device**. The device is only in the title of the document.
- 3 times: a table with error codes was cut every 500 characters. The code is in one chunk and the solution in the next.
- 2 times: the same section exists in five versions of the manual.
- 1 time: a really difficult question.

The measures: title and headings in each chunk, tables as sentences per row, only the current version in the index with older ones as a filter. The recall@5 rises to 89 percent. The model and the database have stayed the same.

## Common mistakes

- Never looking at the chunks.
- Dividing by characters, although there are headings.
- Forgetting the title and the section.
- Tables without column headings.
- A large overlap everywhere. It produces nearly identical results that take up all the places.
- No document ID. Then you can't delete anything specifically.
- Adding rights and dates only later.

## Interview questions with answers

**Question 1: How do you choose the chunking strategy?**

**Answer:** I begin with the structure of the documents: headings, paragraphs, tables. I divide by sections, with an upper limit of about 400 tokens, and join very short ones. Each chunk gets the title and headings. I treat tables and code separately. Then I measure recall@k with real questions and compare one or two other sizes. If exact places are needed as well as context, I search in small pieces and give the model the larger section.

**Why it matters:** "512 tokens with 50 overlap" is a number, not a strategy. The question is whether you look at the documents.

**Real example:** For a collection of questions and answers, the right size was simply "one pair". Any token limit would have made it worse.

**Follow-up:** What's the overlap for? **Answer:** So that a statement at a border is complete in at least one chunk. If I divide by sections, I need hardly any.

---

**Question 2: How do you deal with tables in RAG?**

**Answer:** First I keep them when reading, with a tool that recognises tables. Small ones stay whole as Markdown. In large ones, I repeat the header in each piece, or turn rows into sentences, so that the search finds them. If the questions are about sums, filters and comparisons, I load the table into a database and let a tool query it.

**Why it matters:** In many companies, the most important information is in tables, and the standard ways of dividing destroy them.

**Real example:** For a price list, the assistant named the price of the neighbouring row. After converting to one sentence per row, this mistake disappeared.

**Follow-up:** And with a diagram? **Answer:** I have a model that sees describe it, and store the description as a chunk with a link to the image.

### More questions, short answers

1. **What are parent and child chunks?** Searching in small pieces, reading the larger section around them.
2. **Why a hash per chunk?** To embed only changed ones again.
3. **What test must a chunk pass?** It has to be understandable alone.
4. **How do you remove headers and footers?** Lines that appear on most pages are taken out.

## Quick revision

- Read, look at it, clean it, divide it, add context, store it with metadata.
- By structure and not by characters.
- 200 to 500 tokens as a start. Measure two alternatives.
- Title and headings in the text that's embedded.
- Tables, code, questions and answers: their own rules.
- Metadata: ID, title, section, URL, date, rights, hash, position.

## Quick self-check

1. A chunk says: "In this case, the period is doubled." What's wrong?
2. When does a large overlap do harm?
3. You notice in month three that the access groups are missing in the index. What does it cost?

<details>
<summary>Answers</summary>

1. "This case" isn't in the chunk. It's not understandable alone. The section above it or the headings are missing.
2. If neighbouring chunks are nearly the same, they take up several places in the top 5, and other passages drop out.
3. All chunks have to be updated. If the metadata can be changed separately, that's quick, otherwise everything has to be indexed again.

</details>

## Resources

- [LangChain: text splitters](https://docs.langchain.com/oss/python/integrations/splitters): ready-made ways of dividing
- [Docling](https://github.com/docling-project/docling): reading documents with their structure
- [Chroma: evaluating chunking](https://research.trychroma.com/evaluating-chunking): strategies compared with numbers

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Search with meaning.

**Previous:** [2: Embeddings](02_embeddings.md) · **Next:** [4: Vector databases](04_vector_databases.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2007_rag/topic_01_retrieval_basics/03_chunking.md)*
