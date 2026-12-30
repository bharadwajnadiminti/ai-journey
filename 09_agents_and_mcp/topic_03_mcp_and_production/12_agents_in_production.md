# 12: Agents in production

**[Topic 3: MCP, skills and production](../README.md#topic-3-mcp-skills-and-production)** · **Sub-topic 12 of 12** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [11: Coding agents in depth](11_coding_agents_in_depth.md) · **Next:** [Authentication and authorisation basics (Authentication, authorisation and AI security)](../../10_auth_and_ai_security/topic_01_authentication/01_auth_basics.md)

---

## Overview

A demo agent needs one good run. An agent in production needs ten thousand, also when the server is restarted, the provider is overloaded, two requests arrive at once, or somebody tries to deceive it. This sub-topic collects what makes the difference, and ends with a checklist for going live.

**After this sub-topic you can**

- let long runs work in the background and continue after a crash
- avoid doing anything twice
- set limits per run, user and day
- write an audit log that answers questions
- change an agent while it's running
- decide whether an agent is ready

**Why an AI Engineer needs it:** the step from "it works on my computer" to "it runs reliably" takes longer with agents than with ordinary services. In interviews for experienced positions, this is asked more often than any framework.

## 1. Architecture

```mermaid
flowchart LR
    U["User"] --> A["API<br/>answers at once with run_id"]
    A --> Q[("Queue")]
    Q --> W["Worker<br/>runs the agent"]
    W <--> S[("State after<br/>every step")]
    W --> T["Tools with<br/>rights and limits"]
    W --> L["Audit log,<br/>traces"]
    S -->|"progress"| A
    P["Approval"] --> S
```

**How to read this diagram**

An agent that works for 4 minutes doesn't belong in an HTTP request. Connections break off, and load balancers stop after 60 seconds. This is how it's solved. Read from left to right.

1. **The API accepts the task** and immediately returns a `run_id`. Then it puts the task into the queue ([Background jobs and queues](../../05_fastapi/topic_03_ai_api_patterns/09_background_jobs_and_queues.md)).
2. **A worker** takes it out and runs the agent.
3. **After every step, the state is saved.** If the worker crashes, another one goes on from there.
4. **The arrow "progress":** the API reads the state and shows the user what's happening at the moment.
5. **The tools** have their own rights and limits.
6. **The audit log and the traces** record everything.
7. **The approval at the bottom** also writes into the state. So a person can agree hours later, and no process has to wait for them.

In the middle is the state. Nearly every arrow has something to do with it. That's the part you should plan first.

The worker is **replaceable**: everything important is in the database. If it dies, another one continues.

## 2. State and continuing

After every step, the state is saved, **before** the next one begins:

```python
import json
import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE runs (id TEXT PRIMARY KEY, status TEXT, state TEXT, version INTEGER, dollars REAL DEFAULT 0);
CREATE TABLE effects (key TEXT PRIMARY KEY, result TEXT);""")

def once(key: str, action):
    """Carries out an effect only once, even if the step is repeated."""
    row = db.execute("SELECT result FROM effects WHERE key = ?", (key,)).fetchone()
    if row:
        return json.loads(row[0])
    result = action(key)                                  # the key also goes to the other system
    db.execute("INSERT INTO effects VALUES (?, ?)", (key, json.dumps(result)))
    return result

SENT = []
STEPS = ["look up order", "send mail", "write note"]

def do_step(run_id: str, number: int, crash_at: int | None) -> str:
    name = STEPS[number]
    if name == "send mail":
        once(f"{run_id}:{number}", lambda key: SENT.append(key) or "sent")
    if crash_at == number:
        raise RuntimeError("server restarted")            # after the effect, before saving
    return f"{name}: ok"

def work(run_id: str, crash_at: int | None = None) -> str:
    db.execute("INSERT OR IGNORE INTO runs (id, status, state, version) VALUES (?, 'running', '[]', 1)", (run_id,))
    done = json.loads(db.execute("SELECT state FROM runs WHERE id = ?", (run_id,)).fetchone()[0])
    for number in range(len(done), len(STEPS)):
        done.append(do_step(run_id, number, crash_at))
        db.execute("UPDATE runs SET state = ? WHERE id = ?", (json.dumps(done), run_id))
    db.execute("UPDATE runs SET status = 'finished' WHERE id = ?", (run_id,))
    return f"{len(done)} steps, mails sent: {len(SENT)}"

try:
    work("r1", crash_at=1)
except RuntimeError as error:
    print("crash:", error)
print(work("r1"))                                          # continues at step 1
```

```text
crash: server restarted
3 steps, mails sent: 1
```

The crash came at the most unpleasant moment: the mail had been sent, but the state hadn't been saved. Without `once`, the customer would have received it twice. The key consists of the run and the step, so that a repetition is recognised.

One gap remains: a crash exactly between sending and writing down the effect. That's why the key is also passed on to the other system. Payment services and many others recognise a repeated key themselves (**idempotency key**, [HTTP methods and status codes](../../05_fastapi/topic_01_http_and_rest/01_http_methods_and_status_codes.md)).

You don't have to build this yourself. LangGraph with a checkpointer, Temporal, or AWS Step Functions take over the saving and continuing. The question "what happens when this step runs twice?" remains yours in all of them.

```text
without a key                              with a key per step

send mail                                  send mail, key run7-step3
crash, before the state was saved          crash, before the state was saved
continue: send mail                        continue: key run7-step3 is already known
-> the customer gets it twice              -> skipped, exactly one mail
```

**How to read this diagram**

An agent sends an email and crashes immediately afterwards. On the left is what happens without a key, and on the right what happens with one.

1. **On the left:** the mail is out, but the state hadn't been saved yet. When it's continued, the agent believes that the mail is still to be sent. The customer gets it twice.
2. **On the right:** each step has its own key, `run7-step3`. The mail service has remembered it. When the same key comes a second time, it does nothing and returns the old result.

You can't avoid the crash itself. There's always a tiny moment between "done" and "saved". But you can make sure that repeating it does no harm.

This is called **idempotent**, and it's important for everything that has an effect outside: emails, payments, orders. For pure reading, you don't need it.

## 3. Limits at several levels

A limit per run isn't enough. A user can start 500 runs.

```python
from collections import defaultdict

class Limits:
    def __init__(self, per_run: int = 100, per_user: int = 500, per_day: int = 20_000):
        self.per_run, self.per_user, self.per_day = per_run, per_user, per_day
        self.runs, self.users, self.day = defaultdict(int), defaultdict(int), 0
        self.stopped = False

    def reserve(self, run: str, user: str, cents: int) -> str | None:
        """Before each call. Returns the reason for a refusal."""
        if self.stopped: return "the agent is switched off"
        if self.runs[run] + cents > self.per_run: return "limit of the run"
        if self.users[user] + cents > self.per_user: return "daily limit of the user"
        if self.day + cents > self.per_day: return "daily limit of the company"
        self.runs[run] += cents; self.users[user] += cents; self.day += cents
        return None

limits = Limits(per_run=30, per_user=50)
print([limits.reserve("r1", "asha", 10) for _ in range(4)])
print([limits.reserve("r2", "asha", 10) for _ in range(3)])
limits.stopped = True
print(limits.reserve("r3", "ben", 1))
```

```text
[None, None, None, 'limit of the run']
[None, None, 'daily limit of the user']
the agent is switched off
```

The amounts are whole cents and not `0.10` dollars. With decimal numbers, `0.1 + 0.1 + 0.1` is slightly more than `0.3`, and the third call would already be refused ([Numbers and strings](../../01_python_basics/topic_01_fundamentals/02_numbers_and_strings.md)).

For real, these counters are in Redis or in the database, because several workers use them ([Caching with Redis](../../05_fastapi/topic_03_ai_api_patterns/10_redis_caching.md)).

`stopped` is the **emergency switch**: one value that every worker reads before every step. When something goes wrong at 2 in the morning, somebody has to be able to stop everything without a release and without understanding the code. Practise it once.

## 4. When something doesn't work

| Problem | Behaviour |
|---|---|
| Provider overloaded (429, 529) | Wait with growing intervals, then another model or a later attempt ([Reliability and errors](../../06_llm_engineering/topic_03_llm_applications/08_reliability_and_errors.md)) |
| A tool fails | Error to the agent, and after 3 times: continue without it, and say so |
| Limit reached | Save what's been done so far, hand over to a person with a summary |
| Agent goes in circles | Recognise it, hint, then stop |
| Case doesn't fit | "I can't do this" is a good result. Hand over |

The handover to a person deserves care. Not "error 17", but: what was it about, what's been done, what's unclear, which links help. A good handover makes even a failed run useful.

## 5. The audit log

A trace is for you, for looking for mistakes, and it's deleted after 30 days. The **audit log** is for the question "who did what, and why was it allowed?", even in two years. For every action with an effect:

```python
import hashlib
from datetime import UTC, datetime

LOG: list[dict] = []

def audit(**entry) -> None:
    entry = {"at": datetime(2026, 12, 28, 10, len(LOG), tzinfo=UTC).isoformat(), **entry, "before": LOG[-1]["hash"] if LOG else ""}
    entry["hash"] = hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()[:16]
    LOG.append(entry)

def intact(log: list[dict]) -> bool:
    before = ""
    for e in log:
        content = {k: v for k, v in e.items() if k != "hash"}
        if e["before"] != before or hashlib.sha256(json.dumps(content, sort_keys=True).encode()).hexdigest()[:16] != e["hash"]:
            return False
        before = e["hash"]
    return True

audit(run="r1", on_behalf_of="asha", action="refund", target="order A-1", details={"amount_eur": 80}, allowed_by="approval 4f2a by meera", agent="support v31")
audit(run="r2", on_behalf_of="ravi", action="send_mail", target="ticket 881", details={"template": "delay"}, allowed_by="rule: internal", agent="support v31")
print(intact(LOG))
LOG[0]["details"]["amount_eur"] = 8
print(intact(LOG))
# True
# False
```

Each entry contains the fingerprint of the previous one. If somebody changes something later, it's noticed. In the entries, there are IDs and no contents, because this log is kept for a long time ([Personal data, budgets and audit logs](../../10_auth_and_ai_security/topic_03_api_and_ai_security/12_privacy_and_audit.md)).

`on_behalf_of` is the most important field. The agent never acts "by itself", but always for somebody. If it were only "agent" everywhere, the log would be worthless.

## 6. Changing it while it's running

- **A version** for prompt, tools, model and rules together. Every run keeps the version it began with. Otherwise a run that's been waiting for two days suddenly meets tools that it doesn't know.
- **Evals before every change** ([Evals in CI](../../08_evals_and_observability/topic_03_evals_in_production/07_evals_in_ci.md)), then 5 percent of the users, then more.
- **Old states must be readable**, or old workers continue to run until all old cases are finished.
- **A way back** in one minute. The prompt and configuration can be switched separately from the code.

## 7. Speed and costs

What typically brings the most, in this order:

1. **Prompt caching.** For agents, the most effective measure, because the history always begins in the same way. Fixed content at the front, no time in the system prompt.
2. **Fewer steps** through better tools ([3: Designing good tools](../topic_01_agent_foundations/03_tools_design.md)).
3. **Independent calls at the same time.**
4. **A small model for simple parts,** such as classifying or summarising.
5. **Shorter results** of tools.
6. **The effort setting** of the model, tested with your evals.

And for the feeling of the user: show what's happening. "Looking at your orders", "Checking the policy". Two minutes with progress are bearable, 20 seconds without anything aren't.

## 8. Ready? The checklist

```python
CHECKLIST = {
    "benefit": ["task and success are defined", "compared with a simpler solution"],
    "quality": ["at least 50 tasks, several runs each", "no violation of hard rules", "failures have been read"],
    "limits": ["steps, costs and time per run", "limit per user and day", "emergency switch tested"],
    "safety": ["user comes from the login", "smallest possible rights", "approval for risky actions", "attacks tested"],
    "operation": ["state survives a restart", "repeating does no harm", "traces and audit log", "alarms with a person responsible"],
    "people": ["handover to a person", "users know that it's an AI", "a way to complain or undo"],
}

def ready(done: set[str]) -> None:
    for area, points in CHECKLIST.items():
        open_points = [p for p in points if p not in done]
        print(f"{area:10} {len(points) - len(open_points)}/{len(points)}", "" if not open_points else "missing: " + ", ".join(open_points))

everything = {p for points in CHECKLIST.values() for p in points}
ready(everything - {"emergency switch tested", "attacks tested", "a way to complain or undo"})
```

```text
benefit    2/2
quality    3/3
limits     2/3 missing: emergency switch tested
safety     3/4 missing: attacks tested
operation  4/4
people     2/3 missing: a way to complain or undo
```

"Users know that it's an AI" isn't only polite. In the EU, the AI Act demands it for systems that talk to people.

## How an AI Engineer uses this

An agent for travel bookings works in the pilot with 20 people. Now 3,000 are supposed to use it. You go through the checklist and find four gaps:

- The agent runs within the HTTP request. At 30 users at once, everything stands still. **Change:** queue and workers. Two days.
- When the server was restarted, a flight was booked twice. The airline accepts an idempotency key, but nobody had used it. **Change:** a key from run and step.
- One user had started 80 searches because the page didn't show any progress. **Change:** progress, a limit per user, and only one run per trip at the same time.
- Nobody could answer the question of who had approved a booking for 2,400 euros. **Change:** audit log.

The pilot had been going well for eight weeks, and none of these points had been noticed. With 3,000 users, each would have occurred on the first day.

## Common mistakes

- Agent within the web request.
- State only in memory.
- A limit per run, but none per user.
- "agent" as the person acting in the log.
- Changing the prompt while old runs are waiting.
- An emergency switch that nobody has ever tried.
- Waiting for perfection. Better a small task with a clear limit, live in four weeks.

## Interview questions with answers

**Question 1: What's necessary to bring an agent from a prototype into production?**

**Answer:** Four areas. Operation: queue and workers instead of a web request, the state saved after each step, effects that are carried out only once. Limits: steps, costs and time per run, in addition per user and day, and an emergency switch. Safety: the user from the login, few rights, approvals, tests with attacks. Traceability: traces, evals before each change, an audit log with "on behalf of whom". Then I begin with a small group and a limited task, and extend it by numbers.

**Why it matters:** The question is deliberately open. An ordered answer shows that you've done it before.

**Real example:** In our pilot, everything worked, until a restart led to a double booking. Since then, "what happens if this step runs twice?" is the first question in every review.

**Follow-up:** What would you do first if you only had one week? **Answer:** Limits and the emergency switch, approvals for everything with an effect, and traces. With this, a mistake can't become expensive, and I can see it.

---

**Question 2: How do you prevent an action from being carried out twice?**

**Answer:** Every effect gets a key that's the same for a repetition, for example run ID plus number of the step. Before carrying it out, I check whether the key has already been done, and I pass it on to the other system, if that supports idempotency keys. For systems without this, I first look whether the result already exists. Steps with effects are separate, and the state is saved immediately afterwards.

**Why it matters:** In distributed systems, "exactly once" isn't possible for free. You show that you know the practical solution: at least once, plus recognition.

**Real example:** Our mail service has no keys. So we write the key into a header of the mail and check the outbox before a repetition.

**Follow-up:** Why isn't a check by content enough, for example "same amount, same customer"? **Answer:** Because two equal actions can be intended. A customer can order the same thing twice.

### More questions, short answers

1. **Why not in the HTTP request?** Connections break off, time limits, and a restart loses everything.
2. **Trace or audit log?** The trace is for finding mistakes and is deleted soon. The audit log proves who did what, and is kept.
3. **What does an emergency switch do?** It stops all runs before the next step, without a release.
4. **What does a run take with it when the version changes?** The version it began with.

## Quick revision

- Queue, worker, state after each step.
- A key for every effect.
- Limits: run, user, day. Emergency switch.
- Handover with a summary.
- Audit log: who, on behalf of whom, what, allowed by what.
- One version for everything, a way back in a minute.

## Quick self-check

1. The worker dies after the email but before saving. What happens at the next attempt?
2. The provider can't be reached for 10 minutes. What do your 40 running cases do?
3. "The agent deleted the file." Which information is missing in this log entry?

<details>
<summary>Answers</summary>

1. The step is repeated. The key recognises that the mail has already been sent, and it's skipped.
2. They wait with their saved state, try again at growing intervals, and continue afterwards. Nothing is lost.
3. On whose behalf, which file, when, in which run, by which rule or approval, and which version of the agent.

</details>

## Resources

- [Anthropic: effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents): continuing across several contexts
- [Temporal documentation](https://docs.temporal.io/): long-running processes that survive crashes
- [Stripe: idempotent requests](https://docs.stripe.com/api/idempotent_requests): how a payment service solves it

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of MCP, skills and production.

**Previous:** [11: Coding agents in depth](11_coding_agents_in_depth.md) · **Next:** [Authentication and authorisation basics (Authentication, authorisation and AI security)](../../10_auth_and_ai_security/topic_01_authentication/01_auth_basics.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2009_agents_and_mcp/topic_03_mcp_and_production/12_agents_in_production.md)*
