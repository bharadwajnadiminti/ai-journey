# 9: Caching and model routing

**[Topic 3: Building LLM applications](../README.md#topic-3-building-llm-applications)** · **Sub-topic 9 of 12** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [8: Reliability and errors](08_reliability_and_errors.md) · **Next:** [10: Images, PDFs and audio](10_multimodal_input.md)

---

## Overview

Not every question needs the most expensive model, and not everything has to be processed anew. This sub-topic shows four ways of making an application cheaper and faster without making it worse: prompt caching, answer caches, dividing work between small and large models, and batch processing.

**After this sub-topic you can**

- arrange a prompt so that the provider can reuse it
- check whether prompt caching really works
- decide when an answer cache is allowed
- route requests to a small or a large model, and measure the result
- use batch processing for work that isn't urgent

**Why an AI Engineer needs it:** between a naive implementation and a well-thought-out one, there's often a factor of five to ten in costs, with the same quality. That can decide whether a feature is ever switched on for everybody.

## 1. Prompt caching

With every call, the provider processes your whole prompt. If the first 5,000 tokens are the same each time, this work can be reused. The provider keeps the intermediate result for a while, and you pay much less for reading it.

```mermaid
flowchart LR
    subgraph P["Your prompt"]
        A["Tools<br/>always the same"] --> B["System prompt<br/>always the same"] --> C["Handbook<br/>the same for hours"] --> D["History<br/>grows"] --> E["Question<br/>always new"]
    end
    A -.- F["reused"]
    C -.- F
    E -.- G["calculated anew"]
```

**How to read this diagram**

The big box is one prompt. Its parts are arranged from "never changes" on the left to "always new" on the right.

1. **Tools and system prompt:** the same in every call.
2. **The handbook:** the same for hours.
3. **The history:** it only grows at the end.
4. **The question:** new every time.

The first three parts are read from the cache with the second call. That costs a tenth or less. Only the end is calculated anew.

**The one rule: it's a comparison from the beginning.** Up to the first difference, everything can be reused, and nothing after it. If there's a timestamp in the first line, nothing is ever reused, even though 99 percent of the text is the same. So the date belongs at the end, next to the question.

With Claude, you mark up to where should be stored:

```python
import anthropic

client = anthropic.Anthropic()
HANDBOOK = "Employees get 24 days of leave. " * 300

def ask(question: str):
    return client.messages.create(
        model="claude-opus-5-6", max_tokens=1000,
        system=[
            {"type": "text", "text": "Answer only from the handbook."},
            {"type": "text", "text": HANDBOOK, "cache_control": {"type": "ephemeral"}},     # store up to here
        ],
        messages=[{"role": "user", "content": question}],
    )

usage = ask("How many days?").usage
print(usage.input_tokens, usage.cache_creation_input_tokens, usage.cache_read_input_tokens)
```

What you'd typically see with the first and the second call:

```text
             new    written    read from the cache
1st call      42      2,130          0
2nd call      45          0      2,130
```

- **Writing** costs a little more than normal input (about 1.25 times), and **reading** only a tenth or less.
- An entry lives for about 5 minutes and is extended with every use. A longer time is available for a surcharge.
- There's a minimum length, depending on the model, from about 512 to 4,096 tokens. Shorter prompts aren't stored, without an error message.
- OpenAI and Gemini do it automatically for prompts from about 1,000 tokens on. Look at `cached_tokens` in the usage there.

When is it worthwhile? With the prices above, from the second use on:

```python
def relative_cost(uses: int, write: float = 1.25, read: float = 0.1) -> tuple[float, float]:
    return float(uses), write + (uses - 1) * read

for n in (1, 2, 10):
    without, with_cache = relative_cost(n)
    print(n, without, round(with_cache, 2))
# 1 1.0 1.25
# 2 2.0 1.35
# 10 10.0 2.15
```

### Why it isn't working

If `cache_read_input_tokens` always stays 0, something at the beginning changes each time. The usual suspects:

- the date and time, or a request ID, in the system prompt
- the name of the user in the first line
- JSON whose keys are in a different order each time (`sort_keys=True` helps)
- a list of tools that's put together differently for each user
- a history from which old messages are removed at the front with each step

**Build a prompt like this: from what never changes to what always changes.** Put the date and user data into the last message.

## 2. Reusing whole answers

Prompt caching makes the call cheaper. An **answer cache** saves it completely. You know the pattern from [Caching with Redis](../../05_fastapi/topic_03_ai_api_patterns/10_redis_caching.md). The most important points again:

- Only for answers that are allowed to be the same for everybody.
- Everything that influences the answer belongs in the key: question, language, rights, model, version of prompt and index.
- An expiry date.

### Semantic cache

Here, a similar question counts as a hit too. For this, you compare embeddings ([Embeddings](../../07_rag/topic_01_retrieval_basics/02_embeddings.md)):

```python
import math

def similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))

store = [([0.9, 0.1, 0.0], "You have 24 days of leave per year.")]

def lookup(vector: list[float], threshold: float = 0.95) -> str | None:
    best = max(store, key=lambda entry: similarity(vector, entry[0]))
    return best[1] if similarity(vector, best[0]) >= threshold else None

print(lookup([0.88, 0.12, 0.02]))        # You have 24 days of leave per year.
print(lookup([0.5, 0.5, 0.1]))           # None
```

The danger: "Can I cancel within 14 days?" and "Can I cancel after 14 days?" are very similar and have opposite answers. Numbers, negations and names hardly change an embedding. So:

- a high threshold, tested with real pairs, including pairs that must **not** match
- only for general questions, never for personal ones
- compare numbers and names additionally with exact rules
- look at a sample of the hits regularly

For many applications, prompt caching together with a small model saves nearly as much, without this risk.

## 3. Small and large models

Between the smallest and the largest model, there's a factor of 40 in the price. There are three ways to use this.

**By task.** Every step gets its own model, chosen once and tested. Rewriting a question: small. Writing the answer: medium. Comparing a contract: large. This is the simplest way, and usually brings the most.

**Routing.** Before the call, it's decided whether the request is simple or difficult:

```python
import re

def choose_model(question: str, passages: int) -> str:
    words = len(question.split())
    hard_words = re.search(r"\b(compare|difference|why|calculate|contradict|exception)\b", question.lower())
    if hard_words or words > 40 or passages > 8:
        return "large"
    return "small"

for q in ("How many days of leave do I get?", "Compare the rules for Germany and India."):
    print(choose_model(q, passages=3), "|", q)
# small | How many days of leave do I get?
# large | Compare the rules for Germany and India.
```

Instead of rules, a small classifier or a small model can decide. Rules are cheaper, faster and easier to understand. So begin with them.

**Cascade.** First the small model tries. If a check fails, the large one takes over:

```python
def cascade(question: str, small, large, good_enough) -> tuple[str, str]:
    answer = small(question)
    if good_enough(answer):
        return "small", answer
    return "large", large(question)

has_source = lambda a: "[" in a
print(cascade("Leave?", lambda q: "24 days [1]", lambda q: "...", has_source))
print(cascade("Special case?", lambda q: "Perhaps.", lambda q: "3 days for weddings [4]", has_source))
# ('small', '24 days [1]')
# ('large', '3 days for weddings [4]')
```

This needs a check that you can trust: is the format valid, do the sums fit, is there a source? "Are you sure?" isn't a check.

Calculate honestly. With a cascade, the difficult cases pay for both models and wait twice:

```python
def average_cost(share_small_enough: float, small: float, large: float) -> float:
    return small + (1 - share_small_enough) * large

print(round(average_cost(0.7, 1, 40), 1), round(average_cost(0.2, 1, 40), 1), "instead of 40")    # 13.0 33.0 instead of 40
```

One more alternative that's often forgotten: the same large model with **less effort**. It's simpler than two models, and caches stay usable.

## 4. Never without a measurement

Every measure in this sub-topic can make answers worse, without any error message. So the order is always:

1. Test set and evaluation of the current state ([12: A first LLM application with simple evals](12_first_llm_app_and_evals.md)).
2. Change one thing.
3. Compare quality, costs and time.
4. In production: log which model answered, and look at the ratings separately.

```text
Variant                         right    cost per 1,000    p95
large for everything             91 %      18.00 dollars   7.9 s
small for everything             78 %       0.45 dollars   2.8 s
small for rewriting, large       91 %      17.10 dollars   6.4 s
routing by rules                 90 %       7.20 dollars   5.1 s
```

With such a table, the decision isn't a matter of opinion any more.

## 5. Batch

If the result has time until tomorrow, you can hand in thousands of requests as one job. With the large providers, it costs half and has its own limits. The answer comes within 24 hours, often much faster.

```python
batch = client.messages.batches.create(requests=[
    {"custom_id": f"ticket-{ticket_id}",
     "params": {"model": "claude-haiku-5-5", "max_tokens": 200,
                "messages": [{"role": "user", "content": f"Category of this ticket?\n{text}"}]}}
    for ticket_id, text in tickets
])

# later
if client.messages.batches.retrieve(batch.id).processing_status == "ended":
    for item in client.messages.batches.results(batch.id):
        if item.result.type == "succeeded":
            save(item.custom_id, item.result.message)
```

The results come back in **any order**. So assign them by `custom_id`, never by position. And individual ones can fail. Collect those for a second run.

Suitable for: classifying old tickets, summaries of a complete archive, evaluations at night, creating training data. Not suitable for: everything for which somebody is waiting.

## How an AI Engineer uses this

An assistant costs 11,000 dollars a month. The analysis ([3: Tokens, cost and latency](../topic_01_llm_foundations/03_tokens_cost_latency.md)) shows: 70 percent is input, and the same 4,000 tokens of rules and tools each time.

| Step | Measure | Costs per month | Quality |
|---|---|---|---|
| Start | | 11,000 | 91 % |
| 1 | Date moved to the end, prompt caching | 6,900 | 91 % |
| 2 | Rewriting and titles with a small model | 6,100 | 91 % |
| 3 | 5 instead of 12 passages | 4,300 | 92 % |
| 4 | Nightly evaluation as a batch | 3,700 | 92 % |
| 5 | Routing to the small model for simple questions | 2,900 | 90 % |

Step 1 took an hour and brought the most. Step 5 was the most work, and made it slightly worse. Together with the department, you decide to leave it out. Being able to say "we won't do that" with numbers is just as valuable as the saving.

## Common mistakes

- Something changing at the beginning of the prompt.
- Switching on prompt caching without checking the usage.
- A semantic cache for questions with numbers and exceptions.
- Routing without an evaluation.
- Changing models in the middle of a conversation. The cache of the old model is useless for the new one.
- Batch results assigned by position.

## Interview questions with answers

**Question 1: How do you reduce the costs of an LLM application without losing quality?**

**Answer:** First I measure what the money is spent on. Then, in this order: send less context, arrange the prompt for prompt caching, use small models for simple steps, move what isn't urgent to batch. After every step, I run the evaluation. Only after that do I think about routing or a semantic cache, because they bring more complexity and risk.

**Why it matters:** The order shows experience. First what's free, and then what costs quality.

**Real example:** In one application, 60 percent of the costs disappeared after a timestamp had been moved from the first to the last line of the prompt.

**Follow-up:** How do you notice that a saving did harm? **Answer:** With the test set before the release, and afterwards with ratings, the share of follow-up questions and samples, separately for each model.

---

**Question 2: How does prompt caching work, and what do you have to pay attention to?**

**Answer:** The provider stores the processed beginning of the prompt. If the next request begins in exactly the same way, this part is read instead of calculated, which is much cheaper and gives the first token faster. So I put what's fixed at the front, and what changes at the end. I check it with the usage numbers, because a single changed character at the beginning makes it ineffective, without any error message.

**Why it matters:** It's the most effective measure for long system prompts, for agents and for conversations.

**Real example:** An agent with 25 steps sent its whole history again each time. With caching, the input costs fell by more than 80 percent.

**Follow-up:** Does it change the answer? **Answer:** No. The model calculates with the same content. Only the work for the beginning is saved.

### More questions, short answers

1. **Difference between prompt cache and answer cache?** The first saves processing the input, and the second saves the whole call.
2. **What's a cascade?** The small model first, the large one only if a check fails.
3. **What does batch cost?** With the large providers, usually half.
4. **Why can a semantic cache be dangerous?** Similar questions can have different answers.

## Quick revision

```text
fixed ---------------------------------------------------> changing
tools | rules | documents | history | date, user | question
```

- Check `cache_read_input_tokens`.
- A model for each step instead of one for everything.
- Cascade: only with a reliable check.
- Batch: half the price, any order, use IDs.
- After each change: quality, costs, time.

## Quick self-check

1. The system prompt begins with "Today is Monday, 4 May 2026, 10:32:17." What's the problem?
2. The small model is good enough for only 20 percent of the questions. Is a cascade worth it?
3. Which of these belong in a batch: a chat answer, 50,000 old reviews, the nightly evaluation?

<details>
<summary>Answers</summary>

1. The beginning changes every second, so nothing can ever be reused. The date belongs at the end, and without the seconds.
2. Hardly. You save a little under 20 percent, and 80 percent of the users wait for two models.
3. The reviews and the evaluation.

</details>

## Resources

- [Claude: prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching): minimum lengths and examples
- [OpenAI: prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching): automatic there
- [Claude: batch processing](https://platform.claude.com/docs/en/build-with-claude/batch-processing): limits and results

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Building LLM applications.

**Previous:** [8: Reliability and errors](08_reliability_and_errors.md) · **Next:** [10: Images, PDFs and audio](10_multimodal_input.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2006_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md)*
