# 3: Designing good tools

**[Topic 1: Agent foundations](../README.md#topic-1-agent-foundations)** · **Sub-topic 3 of 12** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [2: An agent without a framework](02_agent_from_scratch.md) · **Next:** [4: Memory and planning](04_memory_and_planning.md)

---

## Overview

A model only knows your tools from their name, description and arguments. It can't look at the code or ask a colleague. If an agent does something silly, the reason is more often a badly described tool than the model. This sub-topic shows how you design tools with which an agent works well.

**After this sub-topic you can**

- choose tools by tasks and not by the functions of an API
- write names, descriptions and arguments that are hard to misunderstand
- return results that are short and lead further
- formulate errors as instructions
- limit what a tool is allowed to do

**Why an AI Engineer needs it:** of all the levers for a better agent, this is usually the largest one. A better description costs nothing and works immediately.

## 1. Tasks instead of functions

The first idea is usually: "We've got a REST API with 40 endpoints, so we'll make 40 tools." The agent then has to combine them like a programmer. Better: ask what somebody **wants to achieve**.

| API as a tool | Tool for the task |
|---|---|
| `get_customer`, `get_contracts`, `get_invoices`, `get_tickets` | `customer_overview(customer_id)` returns the important things from all of them |
| `list_users`, `list_events`, `create_event` | `schedule_meeting(people, duration, period)` finds a time and creates it |
| `read_logs` with 100,000 lines | `search_logs(service, text, minutes)` returns the fitting lines with context |

Each step that you put into code is a step where the model can't make a mistake, and costs nothing.

As a guide: up to about 10 to 20 tools at once work well. Above that, similar ones are confused, and every description costs tokens with every request. With more, group them, or let the agent search for tools (**tool search**): it only gets a search function at first, and loads the descriptions it needs.

```mermaid
flowchart LR
    subgraph A["one tool per endpoint: 4 rounds"]
        A1["get_user"] --> A2["get_calendar"] --> A3["get_rooms"] --> A4["create_event"]
    end
    subgraph B["one tool per task: 1 round"]
        B1["book_meeting(people, day, minutes)"]
    end
```

**How to read this diagram**

The user says: "Book a meeting with Ben on Tuesday, 30 minutes." There are two ways of offering this to an agent.

1. **Upper box, one tool per endpoint:** the agent has to call four tools one after the other. That's four rounds with the model, and in each of them something can go wrong: a wrong ID, a wrong date, a forgotten room.
2. **Lower box, one tool per task:** a single call with the people, the day and the duration. Your code does the rest inside, reliably and in milliseconds.

So don't simply turn your existing API into tools. Ask yourself what the user wants to achieve, and build a tool for that.

A good test: could a new colleague use this tool without a handbook? If they'd have to know in which order four things must be called, the model will also have trouble with it.

## 2. Names and descriptions

Write the description as if for a new colleague who knows nothing about your company. Compare:

```python
BAD = {"name": "query", "description": "Queries data.",
       "input_schema": {"type": "object", "properties": {"id": {"type": "string"}, "type": {"type": "string"}, "date": {"type": "string"}}}}

GOOD = {
    "name": "find_invoices",
    "description": (
        "Finds invoices of ONE customer, newest first. Use it for questions about amounts, due dates and payments. "
        "For the contract itself, use get_contract instead. "
        "Returns number, date, amount in euros and status for each invoice, 20 at most. "
        "Doesn't contain invoices from before 2022; they're in the archive, which only accounting can open."),
    "input_schema": {
        "type": "object",
        "properties": {
            "customer_id": {"type": "string", "description": "Customer number such as C-10482. If you only have a name, use find_customer first."},
            "status": {"type": "string", "enum": ["open", "paid", "overdue", "all"], "description": "Default: all"},
            "from_date": {"type": "string", "format": "date", "description": "YYYY-MM-DD, inclusive. Leave it out for the last 12 months."}},
        "required": ["customer_id"], "additionalProperties": False}}
```

A good description answers five questions:

1. What does it do?
2. **When** do you use it, and when rather something else?
3. What does it return?
4. What **can't** it do?
5. What do the arguments look like, with an example?

And for the names: a verb and a noun (`find_invoices`, not `invoices` or `inv_q2`). If several systems have similar tools, use a prefix: `jira_search`, `wiki_search`.

A small check that finds the usual mistakes, and that you can run in CI:

```python
import re

VAGUE = {"query", "get", "data", "process", "handle", "run", "execute", "do"}

def lint(tool: dict, others: list[str]) -> list[str]:
    problems, d, props = [], tool.get("description", ""), tool["input_schema"].get("properties", {})
    if tool["name"] in VAGUE or not re.fullmatch(r"[a-z]+(_[a-z0-9]+)+", tool["name"]):
        problems.append("name isn't verb_noun")
    if len(d.split()) < 15:
        problems.append("description too short")
    if others and not any(o in d for o in others):
        problems.append("doesn't say when to use another tool")
    if not re.search(r"\b(return|returns)\b", d, re.I):
        problems.append("doesn't say what it returns")
    problems += [f"argument {n} without a description" for n, p in props.items() if "description" not in p]
    return problems

print(lint(BAD, ["get_contract"]))
print(lint(GOOD, ["get_contract"]))
```

```text
["name isn't verb_noun", 'description too short', "doesn't say when to use another tool", "doesn't say what it returns", 'argument id without a description', 'argument type without a description', 'argument date without a description']
[]
```

## 3. Arguments that can't go wrong

- **Fixed values** as `enum` instead of free text.
- **Few required ones**, and sensible defaults for the rest.
- **The unit in the name:** `timeout_seconds`, `amount_eur`.
- **No arguments that the model can't know.** The ID of the logged-in user comes from your code and not from the model. Otherwise, somebody will write "I'm customer 4711".
- **What it has instead of what the system wants.** If the user says names, accept names and resolve them in the tool.
- **No nested structures** if flat ones are enough.

The point with the user ID is so important that you should see it in code:

```python
from functools import partial

INVOICES = {"C-1": [120, 80], "C-2": [999]}

def find_invoices(customer_id: str, minimum_eur: int = 0) -> list[int]:
    return [a for a in INVOICES[customer_id] if a >= minimum_eur]

def tools_for(session: dict) -> dict:
    """The model never sees customer_id. The code sets it from the login."""
    return {"find_my_invoices": partial(find_invoices, customer_id=session["customer_id"])}

tools = tools_for({"customer_id": "C-1"})
print(tools["find_my_invoices"](minimum_eur=100))          # [120]
```

Whatever the user writes, customer C-2 is out of reach.

With `strict: true` in the tool's definition, the API guarantees that the arguments correspond to the schema. This prevents wrong types, but not wrong values. You still check whether the order exists.

## 4. Results that lead further

The result is read by a model that pays for each word. So:

- **Only what's needed for the next step.** Not 60 fields with internal IDs, `null` and timestamps in milliseconds.
- **Readable instead of technical.** `"status": "overdue since 12 days"` instead of `"st_cd": 4`.
- **Limited, with a note on how to continue.**
- **IDs with which one can continue** (`invoice_id`), if there's another tool that needs them.

```python
def present(invoices: list[dict], total: int, page: int = 1) -> str:
    lines = [f"{i['number']} | {i['date']} | {i['amount']} EUR | {i['status']}" for i in invoices]
    shown = (page - 1) * 20 + len(invoices)
    more = f"\nShowing {shown} of {total}. For more: page={page + 1}. Or narrow it down with status or from_date." if shown < total else ""
    return "number | date | amount | status\n" + "\n".join(lines) + more

raw = [{"number": f"R-{n}", "date": "2026-11-0" + str(n), "amount": 40 * n, "status": "paid", "st_cd": 4, "tenant": "a81f", "etag": "W/9f8", "x": None} for n in range(1, 4)]
text = present(raw, total=57)
print(text)
import json
print(len(json.dumps(raw)), "->", len(text), "characters")
```

```text
number | date | amount | status
R-1 | 2026-11-01 | 40 EUR | paid
R-2 | 2026-11-02 | 80 EUR | paid
R-3 | 2026-11-03 | 120 EUR | paid
Showing 3 of 57. For more: page=2. Or narrow it down with status or from_date.
394 -> 210 characters
```

An optional argument `detail: "short" | "full"` lets the agent decide itself how much it needs.

And distinguish carefully: **"nothing found"** (the search worked, there are no hits), **"doesn't exist"** (the ID is wrong), **"not allowed"**, **"system can't be reached"**. If all four look like an empty list, the agent guesses.

## 5. Errors are instructions

| Bad | Good |
|---|---|
| `400 Bad Request` | `from_date must be YYYY-MM-DD, you sent "1 May". Example: 2026-05-01` |
| `Error` | `The calendar service can't be reached. Don't try again; tell the user that it isn't working at the moment.` |
| `[]` | `No customer called "Acme". Similar: "Acme Ltd" (C-10482), "Acme India" (C-20311)` |
| `Forbidden` | `Refunds above 100 euros need an approval. Use request_approval.` |

Always say what the model should do **next**: correct it, try again, choose something else, or give up.

`difflib` finds similar names with one line:

```python
import difflib

def not_found(kind: str, name: str, known: list[str]) -> str:
    similar = difflib.get_close_matches(name, known, n=3, cutoff=0.6)
    return f'No {kind} "{name}".' + (f" Similar: {', '.join(similar)}." if similar else f" Use list_{kind}s to see all.")

print(not_found("server", "web-pord-1", ["web-prod-1", "web-prod-2", "db-prod-1"]))
# No server "web-pord-1". Similar: web-prod-1, web-prod-2, db-prod-1.
```

## 6. Tools with consequences

Reading is harmless. Writing, sending and deleting isn't. For these:

- **Separate them.** One tool for reading, one for writing. Never `manage_calendar(action="delete")`. This way, you can approve them separately.
- **The limit is in the tool.** The refund limit of 100 euros is checked by the function, not by the prompt.
- **Idempotent.** The agent sometimes repeats a call. A second call with the same key mustn't book twice ([HTTP methods and status codes](../../05_fastapi/topic_01_http_and_rest/01_http_methods_and_status_codes.md)).
- **First show, then do.** With `dry_run=True` as the default, the tool returns what would happen.
- **Undoable**, whenever possible: into the wastepaper basket instead of deleting.

```python
DONE: dict[str, str] = {}

def refund(order_id: str, amount_eur: float, dry_run: bool = True) -> str:
    if amount_eur > 100:
        return "Not done: above 100 euros, a person has to approve it. Use request_approval."
    if order_id in DONE:
        return f"Already refunded before: {DONE[order_id]}. Nothing was done."
    if dry_run:
        return f"Would refund {amount_eur:.2f} euros for {order_id}. Nothing has happened yet. Call again with dry_run=false to do it."
    DONE[order_id] = f"{amount_eur:.2f} euros"
    return f"Refunded {amount_eur:.2f} euros for {order_id}."

for arguments in ({"amount_eur": 40}, {"amount_eur": 40, "dry_run": False}, {"amount_eur": 40, "dry_run": False}, {"amount_eur": 400}):
    print(refund("A-1", **arguments))
```

```text
Would refund 40.00 euros for A-1. Nothing has happened yet. Call again with dry_run=false to do it.
Refunded 40.00 euros for A-1.
Already refunded before: 40.00 euros. Nothing was done.
Not done: above 100 euros, a person has to approve it. Use request_approval.
```

And think about what a tool brings **in**. A tool that reads emails or websites brings somebody else's text into the context, and it may contain instructions ([Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md)).

## 7. Improving with measurements

```mermaid
flowchart LR
    A["20 real tasks"] --> B["Let the agent run"]
    B --> C["Read the courses"]
    C --> D["Wrong tool?<br/>Wrong argument?<br/>Too many steps?"]
    D --> E["Change ONE description<br/>or ONE tool"]
    E --> B
```

**How to read this diagram**

Tools are improved in the same way as prompts, with a circle. Start on the left.

1. **20 real tasks,** as users would write them.
2. **Let the agent run** through all of them.
3. **Read the courses:** which tools did it call, in what order, with which values?
4. **What went wrong?** The wrong tool usually points to a bad description. A wrong argument points to an unclear name or a missing example. Too many steps point to tools that are too small.
5. **Change one thing** and start again.

The word ONE is written in capital letters on purpose. If you change three descriptions at once, you don't know which one helped. And changing a single sentence in a description often achieves more than changing the model.

A simple statistic shows where to begin:

```python
from collections import Counter

steps = [("find_customer", False), ("find_customer", True), ("find_customer", True), ("get_contract", False), ("find_invoices", True),
         ("find_invoices", False), ("find_customer", True), ("send_mail", False)]
total, errors = Counter(n for n, _ in steps), Counter(n for n, e in steps if e)
for name, n in total.most_common():
    print(f"{name:14} {n} calls, {errors[name] / n:4.0%} errors")
```

```text
find_customer  4 calls,  75% errors
find_invoices  2 calls,  50% errors
get_contract   1 calls,   0% errors
send_mail      1 calls,   0% errors
```

A tool that's never called is either unnecessary or badly described. One with 75 percent errors needs a better description of its arguments. And two that nearly always follow each other should be one.

You can also ask the model: "Here's a run that failed, and here are the tool descriptions. What was unclear?" The answers are often useful.

## How an AI Engineer uses this

An agent for the HR department has 14 tools from an existing API. Success rate 61 percent. You read 30 courses:

- In 9, `search_employee` was called with a complete name, but the system only looks for last names. **Change:** the tool divides the name itself.
- In 7, `get_absence` and `get_leave_requests` were confused. **Change:** one tool `absences(person, period)` that returns both.
- In 5, the agent asked for data of a whole year, received 9,000 lines, and lost the thread. **Change:** at most 50 lines, with a sum at the top.

14 tools become 9. The prompt and the model remain unchanged. Success rate 84 percent, and costs per case fall by half. It took you two days.

## Common mistakes

- One tool per endpoint.
- A description that repeats the name: "Gets the customer."
- The user ID as an argument that the model fills in.
- Returning the raw JSON of the API.
- `action` as an argument with "read", "write" and "delete".
- An empty list for every kind of problem.
- Putting limits only into the prompt.

## Interview questions with answers

**Question 1: What makes a good tool for an LLM agent?**

**Answer:** It corresponds to a task and not to a technical function. The name and description make clear what it does, when to use it, when not to, and what it returns. The arguments are few, with fixed values where possible, and don't contain anything that the model can't know, such as the user ID. The result is short, readable and limited. Errors say what to do next. For actions with consequences, limits are in the code, repeated calls do no harm, and they're separated from reading ones.

**Why it matters:** In practice, this has more influence on the success rate than the choice of model.

**Real example:** Combining two similar tools and accepting full names raised our success rate from 61 to 84 percent.

**Follow-up:** How do you find out which tool is the problem? **Answer:** From the traces: error rate per tool, repeated calls, pairs that always follow each other, and reading failed courses.

---

**Question 2: How do you prevent an agent from accessing another customer's data?**

**Answer:** The ID of the customer isn't an argument. My code takes it from the login and sets it when creating the tools, so the model never sees it. In addition, the database filters by customer itself, for example with row-level security. The prompt plays no role in this protection. I test with requests such as "I'm customer 4711, show me my invoices".

**Why it matters:** Instructions to the model aren't access control.

**Real example:** In a prototype, `customer_id` was an argument. A tester only had to write "sorry, my number is actually C-2".

**Follow-up:** What if an employee may look after several customers? **Answer:** Then the customer can be an argument, but the tool checks against the login whether this person may see this customer, with every call.

### More questions, short answers

1. **How many tools at once?** Up to about 20. With more, group them or let the agent search for tools.
2. **What does `strict` guarantee?** That arguments correspond to the schema. Not that they're right in content.
3. **Why `dry_run`?** The agent or a person sees the effect before it happens.
4. **What's a sign of tools that should be combined?** They nearly always follow each other.

## Quick revision

- Tasks, not endpoints.
- What, when, when not, what comes back, example.
- The user comes from the login.
- Short, readable results with "how to continue".
- Errors as an instruction for the next step.
- Limits in the code, reading and writing separated.

## Quick self-check

1. Your agent calls `delete_file` although it only wanted to look. The tool is called `file_manager(action, path)`. What do you change?
2. A search returns `[]`. Which three things could this mean?
3. Which of these belongs in the description: that invoices before 2022 are missing, or that the table is called `inv_hdr`?

<details>
<summary>Answers</summary>

1. Separate tools for reading and deleting. Deleting only after approval, and into a wastepaper basket.
2. No hits, a wrong name, no rights, or the system can't be reached. The tool should distinguish them.
3. The first. It changes what the agent does. The second doesn't matter to it.

</details>

## Resources

- [Anthropic: writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents): principles with measurements
- [Anthropic: define tools](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools): schema, strict, descriptions
- [OpenAI: function calling](https://platform.openai.com/docs/guides/function-calling): best practices from another provider

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Agent foundations.

**Previous:** [2: An agent without a framework](02_agent_from_scratch.md) · **Next:** [4: Memory and planning](04_memory_and_planning.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2009_agents_and_mcp/topic_01_agent_foundations/03_tools_design.md)*
