# 3: Tokens, cost and latency

**[Topic 1: How LLMs work and first calls](../README.md#topic-1-how-llms-work-and-first-calls)** · **Sub-topic 3 of 12** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [2: Calling LLM APIs](02_calling_llm_apis.md) · **Next:** [4: Prompting](../topic_02_prompts_and_context/04_prompting.md)

---

## Overview

With a language model, you pay for every token and wait for every token. So length is money and time. This sub-topic shows you how to count, estimate and measure, and where the big savings are.

**After this sub-topic you can**

- count tokens before you send something
- calculate what a call, a user and a month cost
- explain why output is more expensive than input
- distinguish time to first token and tokens per second
- find the most effective way to make an application cheaper or faster

**Why an AI Engineer needs it:** "What will this cost with 10,000 users?" is one of the first questions in every project. If you can answer it with a calculation in five minutes, you're taken seriously. And if you can't, you'll find out with the first bill.

## 1. Counting

For a rough estimate in your head, for English text: 1 token is about 4 characters or 0.75 words. An A4 page has about 500 to 700 tokens.

```python
def rough_tokens(text: str) -> int:
    return max(1, round(len(text) / 4))

print(rough_tokens("Employees get 24 days of paid leave per year."))      # 11
```

It's exact with the model's own way of counting. Every model family divides text differently, so always ask the one you use:

```python
import anthropic

client = anthropic.Anthropic()
count = client.messages.count_tokens(
    model="claude-opus-5-6",
    system="You answer questions about HR rules.",
    messages=[{"role": "user", "content": "How many days of leave do I get?"}],
)
print(count.input_tokens)
```

This call is free and also counts system prompts, tools and images. For OpenAI models, there's the library `tiktoken`, which counts on your own computer:

```python
import tiktoken
encoding = tiktoken.get_encoding("o200k_base")
print(len(encoding.encode("How many days of leave do I get?")))
```

Don't use the counter of one provider for the other. The difference can be 20 percent and more.

What people often underestimate: **structure costs too.** The same content as JSON with long field names easily needs several times as many tokens as a compact table:

```python
import json

rows = [{"employee_department_name": "HR", "remaining_leave_days": 12} for _ in range(20)]
as_json = json.dumps(rows, indent=2)
as_table = "department;days\n" + "\n".join(f"{r['employee_department_name']};{r['remaining_leave_days']}" for r in rows)
print(rough_tokens(as_json), rough_tokens(as_table))       # 390 34
```

## 2. What a call costs

Prices are given per million tokens, separately for input and output:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Price:
    input: float           # dollars per million tokens
    output: float
    cached_input: float

PRICES = {                 # December 2026; look up the current ones
    "claude-haiku-5-5": Price(0.10, 0.50, 0.01),
    "claude-sonnet-5-6": Price(2.00, 10.00, 0.10),
    "claude-opus-5-6": Price(4.00, 20.00, 0.20),
}

def cost(model: str, input_tokens: int, output_tokens: int, cached_tokens: int = 0) -> float:
    p = PRICES[model]
    return (input_tokens * p.input + cached_tokens * p.cached_input + output_tokens * p.output) / 1_000_000

for model in PRICES:
    print(f"{model:18} {cost(model, 3_000, 300):.5f} dollars")
```

```text
claude-haiku-5-5   0.00045 dollars
claude-sonnet-5-6  0.00900 dollars
claude-opus-5-6    0.01800 dollars
```

The output is about five times as expensive as the input per token. The reason: the input can be processed in parallel, and the output is created one token after the other. Still, in many applications the input is the larger item, because it's so much longer: 3,000 tokens of rules, passages and history for 300 tokens of answer.

Don't forget: **thinking tokens count as output**, even when you don't see them. A question with 50 visible tokens can have 2,000 tokens in the background.

## 3. From one call to the monthly bill

Let's estimate an assistant with search for a company:

```python
def monthly_cost(model, users, questions_per_day, input_tokens, output_tokens, workdays=22) -> float:
    calls = users * questions_per_day * workdays
    return calls * cost(model, input_tokens, output_tokens)

INPUT = 600 + 2_400 + 800 + 50       # system prompt + 6 passages + history + question
OUTPUT = 350                         # visible answer plus a little thinking

for model in PRICES:
    print(f"{model:18} {monthly_cost(model, 2_000, 5, INPUT, OUTPUT):>9,.0f} dollars a month")
```

```text
claude-haiku-5-5         123 dollars a month
claude-sonnet-5-6      2,464 dollars a month
claude-opus-5-6        4,928 dollars a month
```

Such a calculation takes five minutes and has great value, even if it's off by 50 percent. It shows whether you're talking about 100 or about 100,000 dollars. And it shows which number matters most. Always calculate per **useful unit** too: per answered question, per processed contract. "4 cents per contract that a person would otherwise read for 20 minutes" is a sentence that a manager understands.

Agents need their own calculation. With each step, the whole history is sent again:

```python
def agent_input(steps: int, start: int = 2_000, per_step: int = 1_500) -> int:
    return sum(start + step * per_step for step in range(steps))

print([agent_input(n) for n in (1, 5, 10, 20)])      # [2000, 25000, 87500, 325000]
```

Twice as many steps cost nearly four times as much. That's why step limits and prompt caching are so important for agents.

## 4. Time

Two numbers describe how fast an answer is:

```mermaid
flowchart LR
    A["Request sent"] -->|"time to first token (TTFT)<br/>network, queue, reading the prompt, thinking"| B["First token"]
    B -->|"output tokens divided by<br/>tokens per second"| C["Last token"]
```

**How to read this diagram**

The line shows how the duration of an answer is made up. There are two parts, and each has its own causes.

1. **From sending the request to the first token:** the way over the network, waiting in the queue, reading your prompt and, with some models, thinking. A long prompt makes this part longer.
2. **From the first to the last token:** the model writes. Its duration is the number of output tokens divided by the speed. 600 tokens at 60 per second take 10 seconds.

So before you try to make something faster, find out which part is the long one. If it's the second, a shorter prompt helps very little. Then you need a shorter answer or a faster model. If it's the first, use the cache or shorten the documents.

```python
def duration(ttft: float, output_tokens: int, tokens_per_second: float) -> float:
    return ttft + output_tokens / tokens_per_second

print(round(duration(0.8, 300, 60), 1))        # 5.8
print(round(duration(0.8, 100, 60), 1))        # 2.5
```

- **TTFT** depends on the length of the input, on the thinking, and on how busy the provider is. This is what users feel in a chat with streaming.
- **Tokens per second** depends on the model. Small models are often two to four times as fast.
- The **total duration** depends mostly on the length of the output.

You measure it like this:

```python
import time

def measure_stream(prompt: str, model: str = "claude-opus-5-6") -> dict:
    start, first = time.perf_counter(), None
    with client.messages.stream(model=model, max_tokens=500,
                                messages=[{"role": "user", "content": prompt}]) as stream:
        for _ in stream.text_stream:
            first = first or time.perf_counter()
        usage = stream.get_final_message().usage
    end = time.perf_counter()
    return {"ttft": round(first - start, 2), "total": round(end - start, 2), "output": usage.output_tokens}

print(sorted(measure_stream("Explain notice periods in three sentences.")))     # ['output', 'total', 'ttft']
```

Measure many times and look at the p50 and p95, not at the average ([Metrics and the statistics you need](../../08_evals_and_observability/topic_01_measuring_quality/03_metrics_and_statistics.md)). The times of a provider vary a lot in the course of a day.

## 5. Making it cheaper

In the order in which it's usually worthwhile:

1. **Send less.** Four good passages instead of 15. Shorten the history. This saves money, time and often improves the answer.
2. **Prompt caching.** The part at the beginning that always stays the same (rules, tools, long documents) is reused by the provider at a tenth or less of the price ([9: Caching and model routing](../topic_03_llm_applications/09_caching_and_model_routing.md)).
3. **A smaller model** for the simple part of the work.
4. **Batch.** What has time until tomorrow costs half with most providers.
5. **Shorter answers.** "Answer in at most three sentences" saves the expensive tokens.
6. **Less effort** for simple tasks.
7. **No call at all.** Rules, a cache, or a normal search are sometimes enough.

```python
before = monthly_cost("claude-opus-5-6", 2_000, 5, 3_850, 350)
calls = 2_000 * 5 * 22
fewer_passages = calls * cost("claude-opus-5-6", 2_650, 350)
plus_caching = calls * cost("claude-opus-5-6", 2_050, 350, cached_tokens=600)
print(round(before), round(fewer_passages), round(plus_caching))       # 4928 3872 3370
```

```mermaid
flowchart LR
    A["send less"] --> B["cache the part<br/>that never changes"] --> C["smaller model for<br/>the easy cases"] --> D["batch for work<br/>that can wait"] --> E["measure quality<br/>after each step"]
```

**How to read this diagram**

Read it from left to right. The steps are sorted: at the beginning are the ones that cost no quality.

1. **Send less.** Are 10 passages really necessary, or are 4 enough? Often the answers even get better.
2. **Cache the part that never changes.** The result stays exactly the same.
3. **A smaller model for the easy cases.** Here it gets more delicate, because you need to know what "easy" is.
4. **Batch for work that can wait,** such as an evaluation overnight. Providers often give you half the price for it.
5. **Measure the quality after each step.** Saving 60 percent is worth nothing if the answers get worse and nobody notices.

Many people start with step 3, because a smaller model is quickly set. Steps 1 and 2 usually bring more and are safer.

## 6. Making it faster

| Measure | Works on |
|---|---|
| Streaming | The feeling: first text after 1 second |
| Shorter answers | Total time |
| Smaller model, less effort | Both |
| Shorter prompt, prompt caching | TTFT |
| Do independent things at the same time (`asyncio.gather`) | Total time with several calls |
| Fewer calls one after the other | Total time |

Look at the last line. If your pipeline rewrites the question, searches, ranks and then answers, there may be three calls to a model one after the other. Leaving out one of them brings more than any faster model.

## How an AI Engineer uses this

"The assistant is too expensive." Before you change anything, you look at where the money goes:

```python
calls = [
    # purpose, number, input tokens, output tokens
    ("answer", 200_000, 6_100, 280),
    ("rewrite question", 200_000, 900, 30),
    ("title of the chat", 40_000, 6_000, 8),
    ("evaluation at night", 60_000, 3_500, 400),
]
total = sum(n * cost("claude-opus-5-6", i, o) for _, n, i, o in calls)
for purpose, n, i, o in sorted(calls, key=lambda c: -c[1] * cost("claude-opus-5-6", c[2], c[3])):
    amount = n * cost("claude-opus-5-6", i, o)
    print(f"{purpose:20} {amount:>7,.0f} dollars  {amount / total:.0%}")
```

```text
answer                 6,000 dollars  66%
evaluation at night    1,320 dollars  14%
title of the chat        966 dollars  11%
rewrite question         840 dollars  9%
```

Now the plan writes itself:

- The **titles** cost 966 dollars, because the whole conversation is sent for eight words. Only the first question and a small model: practically zero.
- The **evaluation** at night has time: batch, half price.
- **Rewriting** is a simple task for a small model.
- For the **answers**, you test 4 instead of 10 passages, and check with the evaluation whether the quality stays the same.

Nobody would have guessed the titles. That's why you log the purpose with every call.

## Common mistakes

- Estimating the costs only from the visible question and answer. Rules, passages, history and tools are the largest part.
- Counting with the wrong tokenizer.
- Forgetting thinking tokens.
- Saving on the model without an evaluation. A wrong answer is more expensive than two cents.
- Comparing the average time instead of the p95.
- No spending limit. An endless loop in an agent can cost hundreds of dollars overnight.

## Interview questions with answers

**Question 1: Estimate the cost of a RAG chatbot for 10,000 users.**

**Answer:** I say my assumptions aloud: 3 questions per user per working day, 22 days, so 660,000 questions a month. Per question, 3,000 input tokens (rules, six passages, history) and 300 output tokens. With a medium model at 2 and 10 dollars per million, that's 0.6 plus 0.3 cents, so about 0.9 cents per question and nearly 6,000 dollars a month. On top come rewriting, embeddings and the infrastructure, which are small in comparison. With caching and fewer passages, I'd expect to save a third or more. Then I'd measure real numbers in a pilot.

**Why it matters:** It's about the way of calculating and about saying your assumptions, not about the exact number.

**Real example:** In an estimate, the question came out as "3 per day". The pilot showed 0.4. The project was ten times cheaper than feared, and was approved.

**Follow-up:** What's the biggest risk in this estimate? **Answer:** The number of questions and the length of the history. That's why I limit both and measure early.

---

**Question 2: Your application is too slow. What do you do?**

**Answer:** First I measure where the time goes, with a trace: search, waiting for the first token, creating the answer, other calls. If it's the output, I shorten the answers or use a faster model. If it's the first token, I shorten the prompt, use caching or less effort. Steps that don't depend on each other run at the same time. And I stream, because the first visible word matters most to the user.

**Why it matters:** Many people immediately say "a smaller model". Without a measurement, that's a guess.

**Real example:** In a system with 9 seconds, 5 seconds were spent on a second call that checked the answer. It now runs after the answer, and only for a sample.

**Follow-up:** Why does a shorter prompt help only a little with the total time? **Answer:** The input is processed in parallel and quickly. The output comes token by token and usually makes up the largest part.

### More questions, short answers

1. **Why is output more expensive than input?** It's created one after the other, and occupies the hardware for longer.
2. **What's TTFT?** Time to first token.
3. **How much does batch processing save?** With the large providers, usually 50 percent, for an answer within a day at the latest.
4. **What counts as output, although nobody sees it?** Thinking tokens.

## Quick revision

```text
cost     = (input * price_in + cached * price_cached + output * price_out) / 1,000,000
duration = TTFT + output tokens / tokens per second
```

- 1 token is about 4 characters (English), more for other languages and for JSON.
- The input is usually larger, the output more expensive.
- Save first by sending less, then caching, then a smaller model, then batch.
- Log purpose, tokens and duration for every call.

## Quick self-check

1. 2,000 input tokens and 500 output tokens at 2 and 10 dollars per million: what does the call cost?
2. An agent needs 20 steps instead of 10. Does it cost twice as much?
3. Which measure helps most against the *feeling* of slowness in a chat?

<details>
<summary>Answers</summary>

1. 0.004 + 0.005 = 0.009 dollars, so about one cent.
2. No, considerably more, because the history grows with every step and is sent again. Without caching, nearly four times as much.
3. Streaming, because the first text appears immediately.

</details>

## Resources

- [Claude: pricing](https://platform.claude.com/docs/en/about-claude/pricing): with caching and batch
- [OpenAI: pricing](https://developers.openai.com/api/docs/pricing): all models
- [tiktoken](https://github.com/openai/tiktoken): counting tokens for OpenAI models

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of How LLMs work and first calls.

**Previous:** [2: Calling LLM APIs](02_calling_llm_apis.md) · **Next:** [4: Prompting](../topic_02_prompts_and_context/04_prompting.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2006_llm_engineering/topic_01_llm_foundations/03_tokens_cost_latency.md)*
