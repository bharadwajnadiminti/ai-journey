# 12: Personal data, budgets and audit logs

**[Topic 3: API and AI security](../README.md#topic-3-api-and-ai-security)** · **Sub-topic 12 of 12** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [11: Prompt injection and AI risks](11_prompt_injection.md) · **Next:** [Containers and images (Docker and CI/CD)](../../11_docker_and_cicd/topic_01_docker/01_docker_basics.md)

---

## Overview

People write things to an assistant that they wouldn't put in any form: illnesses, salary, conflicts with the manager. In this sub-topic, you learn to handle this properly: collect little, remove what isn't needed, delete on time, limit, and record who did what. And you get an overview of the rules by law that you should be able to classify as an engineer.

**After this sub-topic you can**

- say where personal data flow in an AI application
- remove or replace them before they go to a model or into a log
- implement retention periods and deletion on request
- write an audit log that can't be changed unnoticed
- classify the GDPR, the Indian DPDP Act and the EU AI Act roughly

**Why an AI Engineer needs it:** companies only buy AI products that pass their data protection check. The questions in it go to you, because only you know where the data flow. This isn't legal advice. For legal questions, there are lawyers. You supply the facts.

## 1. Where do the data flow?

```mermaid
flowchart LR
    U["User"] --> A["Your app"]
    A --> M["Model provider"]
    A --> DB[("Conversations")]
    A --> V[("Vectors")]
    A --> C[("Cache")]
    A --> T["Traces, logs"]
    A --> E["Eval datasets"]
    DB --> B[("Backups")]
```

**How to read this diagram**

A user types something into your app. Follow the arrows and count in how many places this text ends up.

1. **At the model provider,** in the request.
2. **In the conversations** in your database, and from there in the **backups**.
3. **In the vectors,** if you've made it searchable. The original text is usually stored next to them.
4. **In the cache.**
5. **In traces and logs.** This one is forgotten most often, because nobody thinks of it as a store of personal data.
6. **In eval datasets,** if you've taken over real questions.

If somebody asks you to delete their data, you have to know all of these places. If you only delete the conversation, the text is still in six others.

This picture is the first thing that you draw. For each box, four questions:

1. **Which** personal data end up here?
2. **Why** are they needed here?
3. **How long** do they stay?
4. **Who** has access, and in which country is it?

**Personal data** are all details that refer to a person: name, email and phone, but also an employee number, an IP address, or "the only head of department in Pune". Some are particularly sensitive: health, religion, trade union, biometrics.

People usually forget traces, eval datasets and backups. An eval dataset from real conversations ([Building evaluation datasets](../../08_evals_and_observability/topic_01_measuring_quality/02_eval_datasets.md)) is a copy of personal data.

## 2. Collecting little

What you don't have can't be stolen and doesn't have to be deleted. Ask for each field: what do we need it for today?

- The model doesn't need the name to explain the leave policy.
- For statistics, the category of the question is enough, not its text.
- For debugging, 14 days are enough, not 5 years.
- "We might need it for training some day" isn't a purpose.

## 3. Redaction: removing and replacing

```python
import re

RULES = [
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+\w")),
    ("CARD", re.compile(r"\b(?:\d[ -]?){13,19}\b")),
    ("PAN", re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")),                    # Indian tax number
    ("PHONE", re.compile(r"(?<!\w)\+?\d[\d ()-]{8,}\d\b")),
]

def luhn(number: str) -> bool:
    digits = [int(d) for d in re.sub(r"\D", "", number)][::-1]
    return sum(d if i % 2 == 0 else sum(divmod(d * 2, 10)) for i, d in enumerate(digits)) % 10 == 0

class Redactor:
    """Replaces values with placeholders, and can put them back in the answer."""
    def __init__(self):
        self.values: dict[str, str] = {}

    def hide(self, text: str) -> str:
        for kind, pattern in RULES:
            def replace(m, kind=kind):
                if kind == "CARD" and not luhn(m.group()):
                    return m.group()
                for key, value in self.values.items():
                    if value == m.group():
                        return key
                key = f"[{kind}_{sum(k.startswith('[' + kind) for k in self.values) + 1}]"
                self.values[key] = m.group()
                return key
            text = pattern.sub(replace, text)
        return text

    def restore(self, text: str) -> str:
        for key, value in self.values.items():
            text = text.replace(key, value)
        return text

r = Redactor()
hidden = r.hide("Write to asha@example.com (cc ben@example.com). Card 4111 1111 1111 1111, PAN ABCDE1234F, call +91 98765 43210. asha@example.com is the main one.")
print(hidden)
print(r.restore("I've prepared an email to [EMAIL_1]."))
```

```text
Write to [EMAIL_1] (cc [EMAIL_2]). Card [CARD_1], PAN [PAN_1], call [PHONE_1]. [EMAIL_1] is the main one.
I've prepared an email to asha@example.com.
```

The placeholders are numbered, so that the model can still distinguish two addresses, and the same person always has the same placeholder. The answer gets the real values back, and the model provider never saw them. The table with the values stays with you.

Patterns find numbers and addresses, but not names or "my daughter has diabetes". For this, there are models for named entities, for example **Microsoft Presidio**, and services in the cloud, for example in Bedrock Guardrails ([Bedrock Guardrails](../../12_aws/topic_04_bedrock/20_bedrock_guardrails.md)). None of them finds everything. So measure it like every other model: how many out of 200 marked places are found?

**Removed** means gone. **Pseudonymised** means replaced, with a table for returning. For the GDPR, pseudonymised data are still personal data. **Anonymous** is only what can't be traced back at all, and with free texts, that's hard to achieve.

```mermaid
flowchart LR
    A["Priya, priya@example.com"] -->|"replace"| B["[NAME_1], [EMAIL_1]"] --> C["model"] --> D["answer with<br/>[NAME_1]"] -->|"put back"| E["answer with Priya"]
    T[("table: NAME_1 = Priya<br/>stays with you")] --- B
    T --- D
```

**How to read this diagram**

A text contains the name and address of a customer, and the model doesn't need either of them. Read from left to right.

1. **Replace:** "Priya" becomes `[NAME_1]`, and the address becomes `[EMAIL_1]`.
2. **The table at the bottom** remembers which mark stands for what. It stays with you.
3. **The model only sees the marks** and writes its answer with them: "Dear [NAME_1], ...".
4. **Put back:** your code replaces the mark with the real name. The user doesn't notice anything.

Use numbers in the marks. If there are two people in the text and both are called `[NAME]`, the model can't tell them apart.

And be aware of the limits: a program finds email addresses very reliably, but names only usually. "The boss of the Pune office" is also personal and remains in the text.

## 4. The model provider

Before you send anything there, clarify in writing:

- Are our data used for **training**? With the usual business access to the big providers: no. With free offers for private people, often yes, depending on the setting.
- How long are requests **stored**, and is there an agreement without storage?
- In which **region** are they processed?
- Is there a **contract for data processing**?

If the data may not leave the country or the company at all, there are models in a cloud region ([Amazon Bedrock Architecture and Foundation Models](../../12_aws/topic_04_bedrock/15_bedrock_architecture.md)) or your own ([Open models](../../06_llm_engineering/topic_03_llm_applications/11_open_models.md)).

## 5. Retention and deletion

Every kind of data gets a period, and a job that enforces it every night:

```python
import sqlite3
from datetime import UTC, datetime, timedelta

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE conversations(id INTEGER PRIMARY KEY, user_id INT, created TEXT, hold INT DEFAULT 0);
CREATE TABLE traces(id INTEGER PRIMARY KEY, user_id INT, created TEXT, hold INT DEFAULT 0);
CREATE TABLE eval_cases(id INTEGER PRIMARY KEY, user_id INT, created TEXT, hold INT DEFAULT 0);""")
now = datetime(2026, 12, 28, tzinfo=UTC)
for table in ("conversations", "traces", "eval_cases"):
    db.executemany(f"INSERT INTO {table}(user_id, created, hold) VALUES (?, ?, ?)",
                   [(1, (now - timedelta(days=d)).isoformat(), h) for d, h in ((2, 0), (40, 0), (400, 0), (400, 1))])
    db.execute(f"INSERT INTO {table}(user_id, created) VALUES (2, ?)", (now.isoformat(),))

RETENTION_DAYS = {"conversations": 365, "traces": 30, "eval_cases": 365}        # names come from here, never from outside

def nightly_cleanup() -> dict[str, int]:
    return {t: db.execute(f"DELETE FROM {t} WHERE created < ? AND hold = 0", ((now - timedelta(days=d)).isoformat(),)).rowcount
            for t, d in RETENTION_DAYS.items()}

def erase_user(user_id: int) -> dict[str, int]:
    return {t: db.execute(f"DELETE FROM {t} WHERE user_id = ? AND hold = 0", (user_id,)).rowcount for t in RETENTION_DAYS}

print("night", nightly_cleanup())
print("erase", erase_user(1))
print("left ", {t: db.execute(f"SELECT user_id, hold FROM {t}").fetchall() for t in RETENTION_DAYS})
```

```text
night {'conversations': 1, 'traces': 2, 'eval_cases': 1}
erase {'conversations': 2, 'traces': 1, 'eval_cases': 2}
left  {'conversations': [(1, 1), (2, 0)], 'traces': [(1, 1), (2, 0)], 'eval_cases': [(1, 1), (2, 0)]}
```

`hold` marks what has to be kept because of a legal dispute or a tax rule. Such exceptions are decided by the legal department, not by you.

Think about the other places: vectors, files, cache, the memory of the assistant ([Memory and planning](../../09_agents_and_mcp/topic_01_agent_foundations/04_memory_and_planning.md)). In backups, nobody deletes single rows. The usual solution: backups expire after, say, 35 days, and after restoring, the list of deletions is carried out again.

## 6. Limits per person

Limits aren't only for costs. They also slow down somebody who's tapping data: an employee who suddenly searches 3,000 documents per hour, or a stolen token.

```python
from collections import Counter

today = Counter(asha=42, ben=38, meera=55, dev=47, carl=2900)
values = sorted(today.values())
median = values[len(values) // 2]
print("median", median, "unusual:", {u: n for u, n in today.items() if n > 10 * median})
# median 47 unusual: {'carl': 2900}
```

A simple rule such as "ten times the median" finds astonishingly much. The reaction first of all: slow down and look, not block straight away. Perhaps Carl is preparing an audit.

## 7. The audit log

An ordinary log is there for finding errors. An **audit log** answers "who did what, when, and with which right?", months later, in front of an examiner. So it's structured, complete, and can't be changed unnoticed:

```python
import hashlib
import json

class AuditLog:
    def __init__(self):
        self.entries: list[dict] = []

    @staticmethod
    def _hash(entry: dict) -> str:
        return hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()

    def add(self, **event) -> None:
        previous = self.entries[-1]["hash"] if self.entries else "start"
        entry = {"n": len(self.entries), "previous": previous, **event}
        self.entries.append({**entry, "hash": self._hash(entry)})

    def first_broken(self) -> int | None:
        previous = "start"
        for e in self.entries:
            body = {k: v for k, v in e.items() if k != "hash"}
            if e["previous"] != previous or self._hash(body) != e["hash"]:
                return e["n"]
            previous = e["hash"]
        return None

log = AuditLog()
log.add(at="2026-12-28T10:00:00Z", actor="asha", via="assistant", action="document:read", object="doc-17", result="allowed", rule="own department")
log.add(at="2026-12-28T10:00:03Z", actor="asha", via="assistant", action="document:read", object="doc-99", result="denied", rule="none")
log.add(at="2026-12-28T10:01:10Z", actor="meera", via="web", action="user:invite", object="ben", result="allowed", rule="admin")
print(log.first_broken())                       # None
log.entries[1]["result"] = "allowed"            # somebody covers their tracks
print(log.first_broken())                       # 1
```

Each entry contains the hash of the previous one. Whoever changes one breaks the chain from there on. Whoever recalculates the whole chain is still not noticed, so the last hash or the whole log also goes to a place that the application can't change, for example S3 with Object Lock ([Amazon S3](../../12_aws/topic_02_storage_compute_network/04_amazon_s3.md)).

What belongs in it: logins, refused access, access to sensitive data, changes to rights, exports, deletions, actions of agents (with "via"), and approvals. What doesn't: passwords, tokens, and complete contents. The ID of the document is enough. For AI answers, also record the model, prompt version and document IDs, so that you can explain an answer later.

## 8. The rules by law, as an overview

**GDPR (EU):** applies as soon as you process data of people in the EU, even from India. Its principles: a legal basis, a fixed purpose, as little as possible, a storage limit, security, and proof of all of it. People have rights: information, correction, deletion, and objection. Certain leaks have to be reported within 72 hours.

**DPDP Act (India):** the Indian data protection law of 2023. The rules for it were published in November 2025, and the main obligations apply from May 2027. Similar in spirit: consent with a clear notice, purpose limitation, deletion, security, and reporting of leaks.

**EU AI Act:** doesn't regulate data but AI systems, according to risk:

| Level | Example | What follows |
|---|---|---|
| Forbidden | Social scoring, manipulation | Not allowed |
| High risk | Selection of applicants, creditworthiness, exam marking | Risk management, documentation, logs, human supervision, quality. According to the current state, from December 2027 for these areas |
| Transparency | Chatbots, generated images | Say that it's an AI. Mark generated content. Since August 2026 |
| Minimal | Spam filter | No special obligations |

For you, two things follow from it. Your chatbot says that it's an AI. And if anyone says "let's use it to sort applications", then you know that this is a different league, and that the legal department has to be involved **before** the first line of code.

Dates and details change. So look them up before you rely on them.

## How an AI Engineer uses this

A large customer sends a questionnaire with 140 questions before the contract. You answer the technical part, and with your data flow picture, it takes an afternoon:

- *Where are the data?* Frankfurt, in all seven places of the picture.
- *Are they used for training?* No, contract with the provider attached.
- *How long are they stored?* Conversations 365 days, traces 30 days, with a nightly job. Proof: the log of the job.
- *How do you delete one person?* One command, seven places, a report, in at most 24 hours. Backups expire after 35 days.
- *Who sees contents of conversations?* Nobody by default. Two people with an approval, limited in time, each access in the audit log.
- *Does the model provider see names?* Emails, telephone numbers and tax numbers are replaced beforehand. Found rate in the test: 97%.

In the conversation afterwards, the customer's data protection officer says: "You're the first to tell us a found rate instead of 'we anonymise everything'." Honest, measured answers create trust.

## Common mistakes

- Storing everything for ever, because storage is cheap.
- Forgetting traces, eval datasets and vectors when deleting.
- "Anonymised", although there's a table for returning.
- Complete conversations in the ordinary log.
- An audit log in the same database, changeable by the application.
- Trusting that redaction finds everything.
- Involving data protection only shortly before the start.

## Interview questions with answers

**Question 1: How do you handle personal data in an LLM application?**

**Answer:** I begin with a picture of the data flows: provider, conversations, vectors, cache, traces, eval data, backups. For each place, there's a purpose, a period and access rights. Then I collect less: identifying values are replaced by placeholders before the call and put back in the answer, and logs only contain IDs. A nightly job enforces periods, and one command deletes one person everywhere. With the provider, it's contractually agreed that there's no training, and which region is used. And I measure the found rate of the redaction.

**Why it matters:** You show that you see the whole system and not only the database.

**Real example:** In the first deletion on request, we found the conversations in seven places. Three of them weren't on any list before.

**Follow-up:** What do you do with backups? **Answer:** They expire after a fixed period. When restoring, the deletions that have been recorded since then are carried out again.

---

**Question 2: What belongs in an audit log for an AI assistant?**

**Answer:** Who triggered the action, on whose behalf the assistant acted, which tool with which object, whether it was allowed or refused and according to which rule, the time, and a request ID. For answers, also the model, the prompt version and the IDs of the documents used. No contents and no secrets. It's written to a place that the application can only append to, with a longer period than ordinary logs. And somebody looks at it: refused access that accumulates triggers an alarm.

**Why it matters:** Without it, you can't answer the question "why did the assistant do this?" afterwards.

**Real example:** A customer claimed that the assistant had shown somebody else's contract. The log proved that it had never been loaded.

**Follow-up:** How do you prevent changes? **Answer:** Append only, a separate account, Object Lock, and a chain of hashes as proof.

### More questions, short answers

1. **Pseudonymised or anonymous?** Pseudonymised can be traced back with a table and remains personal data.
2. **Why numbered placeholders?** So that the model can distinguish different people.
3. **What does the EU AI Act demand of an ordinary chatbot?** Above all, that people know they're talking to an AI.
4. **What's a legal hold?** Data that must not be deleted because of a legal case.

## Quick revision

- Draw the data flow: what, why, how long, who.
- Collect less. Replace before the call, restore after.
- Periods with a job, deletion in all places.
- Audit log: who, for whom, what, result, rule. Append only.
- GDPR, DPDP, AI Act: know what they're about, ask lawyers.

## Quick self-check

1. Name three places with personal data that are usually forgotten.
2. The redaction finds 97%. What does that mean for traces?
3. HR would like to sort applications with your assistant. Your first step?

<details>
<summary>Answers</summary>

1. Traces, eval datasets, backups, vectors, or cache.
2. 3% of the values are still in there. So also short periods and restricted access.
3. Not code: talk to the legal department and data protection, because in the EU, this is a high-risk area.

</details>

## Resources

- [GDPR text with explanations](https://gdpr-info.eu/): all articles, easy to search
- [EU AI Act: overview of the Commission](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai): risk levels and dates
- [Microsoft Presidio](https://github.com/microsoft/presidio): finding and replacing personal data

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of API and AI security.

**Previous:** [11: Prompt injection and AI risks](11_prompt_injection.md) · **Next:** [Containers and images (Docker and CI/CD)](../../11_docker_and_cicd/topic_01_docker/01_docker_basics.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2010_auth_and_ai_security/topic_03_api_and_ai_security/12_privacy_and_audit.md)*
