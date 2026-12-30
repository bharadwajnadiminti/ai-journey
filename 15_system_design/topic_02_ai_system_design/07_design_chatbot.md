# 7: Design: a support chatbot

**[Topic 2: AI system design](../README.md#topic-2-ai-system-design)** · **Sub-topic 7 of 11** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [6: Reliability](../topic_01_building_blocks/06_reliability.md) · **Next:** [8: Design: enterprise search with permissions](08_design_enterprise_search.md)

---

## Overview

"Design a chatbot like ChatGPT" is currently the most frequent design question for AI Engineers. In this sub-topic, you go through it completely with the seven steps from [1: A method for design questions](../topic_01_building_blocks/01_design_method.md): from requirements to costs. Afterwards, you have a framework that fits any assistant: customer service, HR, learning platform.

**After this sub-topic you can**

- design a chat system with streaming for millions of users
- store and shorten chat histories
- carry on an answer after a broken connection
- place safety, limits and quality in the design
- estimate the costs, and reduce them

**Why an AI Engineer needs it:** nearly every AI product has a chat inside. The difficult points are always the same: long connections, growing histories, costs per message.

## 1. Clarify

Task: a chat assistant for end customers.

**Functional:** send a message, get the answer as a stream, several conversations, history on all devices, stop, regenerate, rate, attach a file.
**Not (for now):** voice, images, shared chats, plug-ins.
**Non-functional:** 5 million users a day, first token in under 1.5 seconds (p95), 99.9% available, worldwide, histories may be deleted by the user.

Two questions that change the design: do we run the model ourselves, or do we use an API? (Here: API. For your own, see [10: Design: an LLM inference platform](10_design_llm_inference.md).) Does the assistant need company knowledge? (Here: no. With it, [8: Design: enterprise search with permissions](08_design_enterprise_search.md).)

## 2. Estimate

```python
users, messages = 5_000_000, 6
per_second = users * messages / 86_400
peak, seconds = per_second * 3, 8
print(f"messages: {per_second:,.0f} per second, peak {peak:,.0f}, open streams {peak * seconds:,.0f}")
rows = users * messages * 2
print(f"history : {rows / 1e6:,.0f} million rows a day, {rows * 1_500 * 365 / 1e12:,.0f} TB a year")
for name, price_in, price_out, share_cached in (("medium model, no caching", 2, 10, 0.0), ("medium model, 70% cached", 2, 10, 0.7), ("small model, 70% cached", 0.10, 0.50, 0.7)):
    tokens_in, tokens_out = 2_500, 350
    cost = tokens_in * price_in * ((1 - share_cached) + share_cached * 0.1) + tokens_out * price_out
    print(f"{name:26} {cost / 1e6 * 100:5.2f} cents per message, {cost / 1e6 * users * messages:9,.0f} dollars a day")
```

```text
messages: 347 per second, peak 1,042, open streams 8,333
history : 60 million rows a day, 33 TB a year
medium model, no caching    0.85 cents per message,   255,000 dollars a day
medium model, 70% cached    0.53 cents per message,   160,500 dollars a day
small model, 70% cached     0.03 cents per message,     8,025 dollars a day
```

What follows from this: 8,000 open connections are no problem with `async`. The database is large, but simple. **The model bill is the real problem of the design.** So model choice, caching and the length of the history are architecture and not a detail.

## 3. Interface

```text
POST   /conversations                          -> {"id": "c1"}
GET    /conversations?cursor=...               -> list, newest first
GET    /conversations/c1/messages?cursor=...
POST   /conversations/c1/messages              {"text", "client_id"} -> stream of events (SSE)
GET    /messages/m9/stream?after=41            -> carry on after a broken connection
POST   /messages/m9/stop
POST   /messages/m9/feedback                   {"value": -1, "reason": "..."}
DELETE /conversations/c1
```

**SSE instead of WebSocket**: the answer only flows in one direction, SSE is ordinary HTTP, and works through every proxy. You need WebSocket for voice and for real two-way traffic.

`client_id` is created by the browser. If it sends the same message twice because of a bad network, no second answer is created.

## 4. Data

```text
conversations(id, user_id, title, updated_at, summary, summary_until, deleted_at)      index (user_id, updated_at)
messages(id, conversation_id, seq, role, content jsonb, status, release_id, tokens_in, tokens_out, created_at)
                                                                                        key (conversation_id, seq)
```

There are two queries: "my latest conversations" and "the messages of this conversation in order". Both always contain the user or the conversation. So a key-value database such as DynamoDB fits, or PostgreSQL distributed by `user_id`. With 5 million users, both work. For 50,000 users, one ordinary PostgreSQL is enough.

## 5. Diagram

```mermaid
flowchart LR
    U["App"] --> LB["Load balancer"] --> A["Chat service<br/>async"]
    A --> R[("Redis<br/>limits, running streams")]
    A --> D[("Histories")]
    A --> C["Context builder"]
    C --> I["Check input"] --> G["Model gateway"]
    G --> M1["Provider A"]
    G --> M2["Provider B"]
    G --> O["Check output"] --> A
    A --> Q["Queue"] --> W["Titles, summaries,<br/>evals, usage"]
```

**How to read this diagram**

This looks complicated, but there's one main way through it, and the rest is helpers. Follow a message.

1. **App, load balancer, chat service:** the message arrives.
2. **The context builder** puts together the system prompt, the history and the documents.
3. **Check the input,** then on to the **model gateway.** It chooses provider A, or B if A fails.
4. **Check the output,** and back to the chat service, which streams the answer to the user.
5. **At the side:** Redis holds the limits and the running streams, and the histories are in the database.
6. **At the bottom, the queue:** everything that the user doesn't have to wait for, such as a title for the conversation, summaries and evals.

In an interview, draw the main way first and explain it. Add the helpers only afterwards. Otherwise, nobody can follow you.

**One message on its way:**

1. Check login and limits (Redis). Too much? 429 with a time.
2. Save the message with `client_id`.
3. Build the context: system prompt, summary, the last messages.
4. Check the input, in parallel with the model call.
5. The gateway chooses the model, streams, and counts tokens.
6. Pieces go to the browser and at the same time into a Redis stream.
7. At the end: save the answer, the usage into the queue. Title and summary are created later.

## 6. Going deeper: the context grows

Without a limit, message 60 costs 30 times as much as the first, because the whole history is sent every time. Strategies from [Context engineering](../../06_llm_engineering/topic_02_prompts_and_context/05_context_engineering.md), here as a calculation:

```python
def cost_of_conversation(turns, strategy, user=80, answer=350, system=800, window=6, summary=400):
    total = 0
    for t in range(turns):
        history = t * (user + answer)
        if strategy == "sliding": history = min(history, window * (user + answer))
        if strategy == "summary": history = min(history, window * (user + answer)) + (summary if t > window else 0)
        total += system + history + user
    return total

print("input tokens for a conversation with")
for turns in (5, 20, 60):
    print(f"{turns:3} turns:", {s: cost_of_conversation(turns, s) for s in ("everything", "sliding", "summary")})
```

```text
input tokens for a conversation with
  5 turns: {'everything': 8700, 'sliding': 8700, 'summary': 8700}
 20 turns: {'everything': 99300, 'sliding': 60170, 'summary': 65370}
 60 turns: {'everything': 813900, 'sliding': 198570, 'summary': 219770}
```

With prompt caching, the balance shifts: an unchanged history costs only a tenth. A **sliding window** changes the beginning with each message and thereby **destroys** the cache. So better: let the history grow, and only shorten it rarely and by a lot, for example at 20,000 tokens down to 3,000 with a summary. In between, everything is cached.

```text
turn 1     [system][1]
turn 2     [system][1][2]
turn 20    [system][1][2][3] ... [18][19][20]                everything, every time

sliding    [system]                  [15][16][17][18][19][20]     the beginning is forgotten
summary    [system][summary of 1-14] [15][16][17][18][19][20]     the important things remain
```

**How to read this diagram**

Each square bracket is a part that's sent along to the model. The numbers are the turns of the conversation.

1. **Turn 1, 2 and 20:** without a countermeasure, everything is sent again every time. In turn 20, that's twenty times as much as at the beginning, and you pay for it with every turn.
2. **Sliding:** only the last six are sent. The size stays the same. But what was said at the beginning is forgotten, for example "I'm allergic to nuts".
3. **Summary:** 1 to 14 are shortened to a few sentences, and the newest ones stay word for word. The important things remain.

With the third one, create the summary in the background and not while the user is waiting. And don't create it anew with every turn, but perhaps every ten turns. Otherwise, the beginning of the prompt changes every time, and the cache of the provider no longer helps.

## 7. Going deeper: the connection breaks off

In the underground, the mobile connection breaks off after 200 tokens. Does the user start from the beginning? Does the model carry on calculating?

The solution: generating is **separate** from the connection. The answer goes piece by piece into a buffer with numbers, and the browser says where it had got to:

```python
import asyncio

class Stream:
    def __init__(self): self.parts, self.done, self.new = [], False, asyncio.Condition()
    async def write(self, text):
        async with self.new: self.parts.append(text); self.new.notify_all()
    async def close(self):
        async with self.new: self.done = True; self.new.notify_all()
    async def read(self, after=-1):
        while True:
            async with self.new:
                await self.new.wait_for(lambda: len(self.parts) > after + 1 or self.done)
                batch, finished = self.parts[after + 1:], self.done
            for part in batch:
                after += 1; yield after, part
            if finished: return

async def generate(stream):
    for word in "You have 30 days of leave this year .".split():
        await stream.write(word); await asyncio.sleep(0.01)
    await stream.close()

async def main():
    s = Stream(); task = asyncio.create_task(generate(s))
    async for number, word in s.read():
        print(number, word, end=" | ")
        if number == 3: break                                     # connection breaks off
    print("... connection lost"); await asyncio.sleep(0.03)
    print("carried on:", [w async for _, w in s.read(after=3)]); await task
asyncio.run(main())
```

```text
0 You | 1 have | 2 30 | 3 days | ... connection lost
carried on: ['of', 'leave', 'this', 'year', '.']
```

In operation, the buffer is a Redis stream with an expiry of one hour, because the new connection may land on another server. **Stop** sets a flag that the generating process looks at. Then it really ends the call with the provider, which saves money.

```mermaid
sequenceDiagram
    participant M as model
    participant P as buffer
    participant B as browser
    M->>P: pieces 1 to 200
    P-->>B: pieces 1 to 200
    Note over B: connection breaks off
    M->>P: pieces 201 to 350, the model carries on
    B->>P: I'm back, I've got as far as 200
    P-->>B: 201 to 350, and then live
```

**How to read this diagram**

A user is on the train and loses the connection in the middle of the answer. In the middle of the picture is a buffer that saves everything. Time runs from top to bottom.

1. **Pieces 1 to 200** go from the model into the buffer and from there to the browser.
2. **The connection breaks off.** The model doesn't notice this and carries on writing into the buffer, up to 350.
3. **The browser is back** and says how far it got: up to 200.
4. **The buffer sends 201 to 350** all at once, and after that it goes on live.

Without the buffer, the answer would be lost, and the user would ask again. You'd pay twice.

That's what the numbers on the pieces are for. In SSE, this is already provided for: the browser sends the last number along automatically, in the header `Last-Event-ID`.

## 8. Going deeper: safety and quality

- **Input and output checks** ([Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md)): a small, quick model. The output check works on sections of the stream, and can break it off.
- **Dangerous topics**: self-harm, medicine, minors. Rules, fixed help offers, clear refusals.
- **Limits**: messages per hour, tokens per day, per user and in total. Protection against abuse through mass registration.
- **Quality**: thumbs, reasons, regenerate rate, a daily sample with a judge, evals before each release ([Evals in CI](../../08_evals_and_observability/topic_03_evals_in_production/07_evals_in_ci.md)).
- **Data protection**: deletion also in backups and traces after a period, no training without consent.

## 9. Costs

The levers, in order of effect:

1. **Router**: simple messages ("thanks", "translate this") to the small model. Often 60 to 70% of the traffic.
2. **Prompt caching** with a fixed beginning.
3. **Shorter answers**: output costs five times as much as input.
4. **Shorten the history** in large steps.
5. **Free and paying users** with different limits and models.

## 10. Weak points

- **Provider fails**: second provider in the gateway, tested regularly ([6](../topic_01_building_blocks/06_reliability.md#6-graceful-degradation)).
- **Provider limit reached**: queue for a few seconds, then the small model.
- **Hot user**: a script with 10,000 messages. Limit.
- **A release makes the answers worse**: canary and going back.
- **Region**: users in India, model in the USA: 200 ms more. With 1 second to the first token, bearable, but the service itself should be near.
- **Ten times the load**: the service scales by itself, the histories by `user_id`, the provider limit has to be negotiated.

## How an AI Engineer uses this

You aren't building ChatGPT but the assistant of an online shop with 40,000 chats a month. The same design, a size smaller:

| Part | Large | You |
|---|---|---|
| Histories | Distributed by user | A table in PostgreSQL |
| Stream buffer | Redis cluster | Redis, or left out for now |
| Gateway | Own service | A module with two providers |
| Checks | Own models | The provider's guardrails plus rules |
| Queue | SQS, dozens of workers | A table and one worker |

What you keep from the large version: `client_id` against double messages, status per message, `release_id`, limits per user, and feedback with a reason. These five cost one day at the beginning, and weeks later on.

The most important decision was made by a number: 71% of the first messages are "Where's my order?". This isn't a task for a large model, but for a button with a tool behind it. The costs fell by half before a single line of the chat had been written.

## Common mistakes

- Beginning with the model instead of the requirements.
- Always sending the complete history.
- A sliding window that destroys the prompt cache.
- Tying the generating to the connection.
- Only drawing the good case, without limits, checks and a second provider.
- No feedback in the design.

## Interview questions with answers

**Question 1: Design a chat assistant for 5 million daily users.**

**Answer:** (As a short version of the sections above.) I clarify the scope: text, streaming, several conversations. Estimate: around 350 messages per second, 1,000 at the peak, 8,000 open streams, tens of terabytes a year, and a model bill that dominates everything. Interface: POST for a message with SSE as the answer. Stateless async services behind a load balancer, histories in a database distributed by user, Redis for limits and running streams, a gateway to several model providers, a queue for titles, summaries and evaluation. I go deeper into the context: growing history with caching, shortened rarely by a summary. And into reliability: carrying on after a break, second provider, limits. Quality through feedback, samples and evals before every release.

**Why it matters:** Precisely this overview in three minutes is what you should be able to do aloud. Then they'll choose where to go deeper.

**Real example:** Practise it with a clock. The first time, everybody needs ten minutes.

**Follow-up:** Where's the largest risk? **Answer:** Costs and quality, not the technology. A wrong model choice costs more per day than the servers per month.

---

**Question 2: How do you store the memory of an assistant across conversations?**

**Answer:** Separately from the histories. After a conversation, a background job extracts lasting facts: "works with Python", "prefers short answers", with the source and time. They're stored per user, compared with existing ones, so that contradictions replace the old one. At the beginning of a new conversation, a few that fit are inserted into the context. The user can see them, correct them and delete them. Sensitive things such as health aren't stored, or only after being asked.

**Why it matters:** It's the usual next question. Visibility and deletion distinguish a mature answer.

**Real example:** Without comparing, one of our users had five "current" job titles.

**Follow-up:** Why not simply search all old conversations? **Answer:** Possible as a supplement, but expensive and imprecise. Facts are short, checked and can be deleted individually.

### More questions, short answers

1. **SSE or WebSocket?** SSE for text answers, WebSocket for voice and real two-way traffic.
2. **What's `client_id` for?** So that a message sent twice only gets one answer.
3. **How does stop work?** A flag that ends the generating, including the call with the provider.
4. **What's a model gateway?** One place that chooses models, counts, limits and switches over on failure.

## Quick revision

- Numbers: 350 per second, 8,000 streams, model bill dominates.
- SSE, `client_id`, status per message.
- Generating separate from the connection, buffer with numbers.
- Let the history grow and shorten rarely, because of the cache.
- Router, caching, short answers.

## Quick self-check

1. Why does a sliding window harm the prompt cache?
2. The user closes the tab in the middle of the answer. What should happen?
3. Which part of the design would you simplify first for 1,000 users?

<details>
<summary>Answers</summary>

1. The beginning of the prompt changes with each message, and the cache only applies to an unchanged beginning.
2. Decide it: finish and save it, so that it's there when they return, or stop after some time to save costs.
3. The distributed database and the stream buffer: one PostgreSQL is enough.

</details>

## Resources

- [Hello Interview: problem breakdowns](https://www.hellointerview.com/learn/system-design/problem-breakdowns/overview): worked-out problems, among them chat systems
- [MDN: server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events): including carrying on with `Last-Event-ID`
- [Anthropic: prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching): rules and prices

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of AI system design.

**Previous:** [6: Reliability](../topic_01_building_blocks/06_reliability.md) · **Next:** [8: Design: enterprise search with permissions](08_design_enterprise_search.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2015_system_design/topic_02_ai_system_design/07_design_chatbot.md)*
