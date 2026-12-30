# 10: Design: an LLM inference platform

**[Topic 2: AI system design](../README.md#topic-2-ai-system-design)** · **Sub-topic 10 of 11** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [9: Design: a document processing pipeline](09_design_document_pipeline.md) · **Next:** [11: Design: a multi-tenant AI product](11_design_multi_tenant_ai_saas.md)

---

## Overview

"Design a service that serves large language models": behind an API like that of OpenAI, or for your own company with several teams. In this sub-topic, you connect what you learned about GPUs, KV cache and batching with ordinary system design: routing, queues, scaling, costs.

**After this sub-topic you can**

- calculate how many GPUs are needed for a given load
- design a gateway with limits, priorities and accounting
- distribute requests in a way that uses the prefix cache
- plan scaling with start-up times of minutes
- judge separate prefill and decode, and several models on one platform

**Why an AI Engineer needs it:** the question is asked at companies that run models themselves, and at all those that sell AI infrastructure. It also shows whether you understand why tokens cost what they cost. The basics are in [Serving models with vLLM](../../14_fine_tuning_and_llmops/topic_02_llmops/06_serving_with_vllm.md).

## 1. Clarify

An internal platform for a group of companies: 30 teams, open models, their own data centre or rented GPUs.

- **Functional:** chat with streaming, embeddings, batch jobs, LoRA adaptations of the teams, compatible with the OpenAI interface.
- **Load:** 60 requests per second at the peak, on average 3,000 tokens in and 300 out.
- **Speed:** first token under 1 second (p95), then at least 25 tokens per second.
- **Availability:** 99.9%.
- **Fairness:** no team may slow down the others.

Not: training, image generation.

## 2. Estimate

```python
from math import ceil

rate, tokens_in, tokens_out, cached = 60, 3_000, 300, 0.6
prefill = rate * tokens_in * (1 - cached)                       # tokens per second that really have to be calculated
decode = rate * tokens_out
GPU = {"prefill": 25_000, "decode": 2_500}                      # measured on one GPU, our model, within the promised speed
need = prefill / GPU["prefill"] + decode / GPU["decode"]
print(f"prefill {prefill:,.0f} tokens/s, decode {decode:,.0f} tokens/s")
print(f"GPUs by calculation {need:.1f}, with 70% target utilisation {ceil(need / 0.7)}, plus one spare: {ceil(need / 0.7) + 1}")
without = rate * tokens_in / GPU["prefill"] + decode / GPU["decode"]
print(f"without the prefix cache: {ceil(without / 0.7) + 1}")
average_load = 0.3
dollars = (ceil(need / 0.7) + 1) * 2.5 * 24 * 30
tokens_month = rate * average_load * (tokens_in + tokens_out) * 86_400 * 30
print(f"{dollars:,.0f} dollars a month, {dollars / tokens_month * 1e6:.2f} dollars per million tokens (in and out together)")
```

```text
prefill 72,000 tokens/s, decode 18,000 tokens/s
GPUs by calculation 10.1, with 70% target utilisation 15, plus one spare: 16
without the prefix cache: 22
28,800 dollars a month, 0.19 dollars per million tokens (in and out together)
```

The measured values for your model and your GPU have to come from a load test. The most important things: prefill and decode are **two different loads**, the prefix cache saves whole GPUs, and the average utilisation decides the price.

## 3. Interface

Compatible with OpenAI, so that all existing programs run:

```text
POST /v1/chat/completions    model="chat-large", stream=true          header: Authorization, X-Priority
POST /v1/embeddings
POST /v1/batches             file with thousands of requests, finished within 24 hours, half the price
GET  /v1/models
GET  /usage?team=...&from=...
```

`chat-large` is an **alias**. Which model is behind it, the platform decides. This way, it can be exchanged without 30 teams changing their code. Whoever needs a fixed version names `chat-large@2026-12-01`.

## 4. Diagram

```mermaid
flowchart LR
    T["Teams"] --> G["Gateway<br/>login, limits,<br/>accounting"]
    G --> R["Router<br/>by model, prefix<br/>and load"]
    R --> A["Model A<br/>copies 1 to 6"]
    R --> B["Model B<br/>copies 1 to 2"]
    R --> E["Embeddings"]
    G --> Q["Batch queue"] -->|"when there's room"| R
    G -->|"overflow"| X["External API"]
    A --> M["Metrics"] --> S["Autoscaler"]
    G --> U[("Usage")]
```

**How to read this diagram**

30 teams use the same models, and you're building the platform in between. Follow a request from left to right.

1. **The gateway:** who are you, are you within your limit, and who pays?
2. **The router** decides which copy of which model gets it. It looks at the load and at whether a copy already has the beginning of the prompt in its cache.
3. **The models** run in several copies, depending on how much they're used.
4. **Batch queue:** work that has time waits here until there's room.
5. **Overflow:** if everything is full, an external provider helps out.
6. **Metrics and autoscaler:** if the load rises, more copies are started.

Why divide the gateway and the router? The gateway knows people and money, and the router knows graphics cards. They're changed for different reasons, and often by different people.

- **Gateway**: stateless, CPU. Login, limits, counting, logging, retries, switching over. Ready-made: LiteLLM, Envoy AI Gateway, Kong and others.
- **Router**: knows the state of the GPUs.
- **Model copies**: vLLM or SGLang.
- **Weights** are in a store near the GPUs, the image already on the nodes.

## 5. Going deeper: fair limits

Requests are the wrong unit: one has 100 tokens, another 100,000. So a **token bucket** per team, that is filled up evenly:

```python
class TokenBucket:
    def __init__(self, per_second, burst): self.rate, self.burst, self.level, self.last = per_second, burst, burst, 0.0

    def take(self, now, estimated):
        self.level = min(self.burst, self.level + (now - self.last) * self.rate); self.last = now
        if estimated > self.level:
            return False, round((estimated - self.level) / self.rate, 1)            # Retry-After
        self.level -= estimated
        return True, 0.0

    def correct(self, estimated, used): self.level += estimated - used               # settle after the answer

b = TokenBucket(per_second=1_000, burst=20_000)
print("large request     ", b.take(0, 15_000))
print("another one       ", b.take(1, 15_000))
b.correct(15_000, 4_000)                                                             # max_tokens was much too high
print("after settling    ", b.take(1, 15_000))
```

```text
large request      (True, 0.0)
another one        (False, 9.0)
after settling     (True, 0.0)
```

Before the answer, nobody knows how long it'll be. So one reserves input + `max_tokens` and settles afterwards. That's why, with many providers, a too high `max_tokens` uses up your own limit.

With several gateways, the level is in Redis, as a script, so that reading and changing happen in one step.

Several classes: **interactive** first, **batch** only when there's room, and interrupted if necessary. Batch fills up the nights. That's why providers sell it at half the price.

## 6. Going deeper: routing with the prefix cache

If the system prompt of a team is already in the cache of GPU 3, a request there needs a tenth of the prefill time. But if everything goes to GPU 3, it's overloaded.

```python
import random

def simulate(policy, gpus=6, teams=30, n=6_000, slots=8, seed=0):
    rng = random.Random(seed)
    caches, load, computed, worst = [[] for _ in range(gpus)], [0.0] * gpus, 0, 0.0
    for _ in range(n):
        team = rng.choices(range(teams), [1 / (t + 1) for t in range(teams)])[0]
        if policy == "random": g = rng.randrange(gpus)
        elif policy == "least load": g = min(range(gpus), key=lambda i: load[i])
        elif policy == "always the same GPU": g = team % gpus
        else:                                                       # has it in the cache AND isn't much fuller than the emptiest one
            warm = [i for i in range(gpus) if team in caches[i] and load[i] < min(load) + 4_000]
            g = min(warm or range(gpus), key=lambda i: load[i])
        work = 500 + (0 if team in caches[g] else 2_500)            # own text, plus the system prompt if it isn't there
        computed += work; load[g] += work
        if team in caches[g]: caches[g].remove(team)
        caches[g].append(team); caches[g][:] = caches[g][-slots:]   # room for 8 system prompts
        worst = max(worst, max(load))
        load = [max(0.0, l - 200) for l in load]
    return computed / (n * 3_000), worst

for policy in ("random", "least load", "always the same GPU", "prefix and load"):
    share, worst = simulate(policy)
    print(f"{policy:20} {share:4.0%} of the prompt tokens calculated, longest queue {worst:9,.0f} tokens")
```

```text
random                55% of the prompt tokens calculated, longest queue   514,100 tokens
least load            56% of the prompt tokens calculated, longest queue   484,100 tokens
always the same GPU   17% of the prompt tokens calculated, longest queue    11,000 tokens
prefix and load       17% of the prompt tokens calculated, longest queue     6,400 tokens
```

The first two calculate the same system prompts again and again. The GPUs can't keep up, and the queue grows without end. With "always the same GPU" it works, but the largest team fills up one of them. Considering both wins: little calculating **and** the shortest queue. Ready-made routers do precisely this (the inference extension of the Kubernetes gateway, llm-d, NVIDIA Dynamo, and the router from vLLM's production stack).

```mermaid
flowchart LR
    R["request of team A"] --> C{"which GPU has<br/>its prompt in the cache?"}
    C --> G{"GPU 3: is there<br/>still room?"}
    G -->|"yes"| Y["GPU 3: a tenth of<br/>the prefill time"]
    G -->|"no"| N["the emptiest GPU:<br/>calculate again"]
```

**How to read this diagram**

A request comes in, and there are several graphics cards. Which one should get it?

1. **Which GPU already has the prompt in its cache?** Team A always sends the same long system prompt. GPU 3 calculated it a moment ago.
2. **Is there still room on GPU 3?** If yes, it goes there, and reading the prompt only takes a tenth of the time.
3. **If not:** to the emptiest one. The prompt is then calculated again there. That costs more, but nobody has to wait in line.

A normal load balancer distributes evenly and doesn't know anything about this. Then every GPU has to calculate every prompt once.

The second question is just as important as the first. If you only looked at the cache, all the requests of the largest team would end up on a single card, while the others have nothing to do.

## 7. Going deeper: scaling

A new copy needs: a free GPU (minutes to never), the image, loading the weights, warming up. Together 3 to 15 minutes. So:

- **Scale by waiting requests and the use of the KV cache**, not by GPU use.
- **A reserve** that's always running, and a plan by the clock.
- **Bridge peaks**: pause batch jobs, queue for a few seconds, overflow to an external API (only if the data permit it).
- **Load faster**: weights on local disks, streamed directly into the GPU.
- **Rarely used models**: share GPUs, many LoRAs on one base model, or switch off and accept a cold start.

**Update without interruption:** first start new copies, then let the old ones finish their streams (up to a few minutes!), and only then stop them.

## 8. Going deeper: separate prefill and decode

Prefill calculates a lot, decode waits for memory. On the same GPU, a prompt of 100,000 tokens slows down all the running answers. With large installations, they're therefore **separated**: some GPUs only read prompts, transfer the KV cache through a fast network, and others only write answers. Each group is scaled on its own.

For our 16 GPUs, it's hardly worthwhile yet. Chunked prefill is enough. Mention it as "from several dozen GPUs on, I'd look at it".

## 9. Weak points

- **A GPU fails**: the running answers on it are lost. The gateway repeats them on another one, if nothing has been sent to the user yet. Otherwise, continue from the text written so far.
- **One team goes wild**: limit and priority.
- **Very long prompts**: their own copies or a limit.
- **Memory full**: vLLM throws out running requests and calculates them again. Visible as `preemptions` in the metrics. If it happens often: fewer simultaneous ones.
- **A model gets worse after an update**: evals and canary, the alias points back.
- **Data**: prompts of different teams share one cache. Separate it by tenant (`cache_salt`), because otherwise one can tell from the response time whether somebody else has sent the same prompt.

## How an AI Engineer uses this

Your company with 30 teams doesn't need this platform immediately. The way there:

1. **First only the gateway**, in front of external APIs. One place for keys, limits, costs per team. This brings 80% of the benefit and needs one server without a GPU.
2. After three months, the numbers are on the table: 70% of the tokens come from two applications, both classify texts, both could run with a small model.
3. **Two GPUs** with an open model for these two. The alias `classify-small` now points to it. The teams only notice it by the bill.
4. For everything else, external APIs remain. Overflow goes there too.

The mistake would have been to begin with six GPUs for all. The gateway has shown what's worthwhile. And because it speaks the OpenAI interface, the change was one line in a configuration.

## Common mistakes

- Calculating with peak values of the manufacturer instead of a load test.
- Only considering requests per second, not tokens.
- Round robin.
- Autoscaling without considering the start-up time.
- Limits by requests.
- Planning 30% average utilisation and calculating the price with 100%.
- One shared prefix cache for separate customers.

## Interview questions with answers

**Question 1: Design a service that serves an LLM for many teams.**

**Answer:** I ask about the load in tokens, the speed and the models. From measured values for prefill and decode per GPU, I calculate the number, with 70% utilisation and a spare. In front, a stateless gateway with login, limits by tokens, accounting and aliases for models. Behind it, a router that considers the prefix cache and load. Then copies with vLLM: continuous batching, paged cache. Batch jobs fill gaps with low priority. I scale by waiting requests with a reserve, because starting takes minutes. If GPUs fail or are full, there's an overflow to an external provider, if the data allow it. I monitor TTFT, time between tokens, waiting requests, cache use and costs per team.

**Why it matters:** The interviewer wants to see that you know the special features compared with a web service: tokens, memory, prefix cache, slow starting.

**Real example:** Routing by prefix and load reduced the calculated prompt tokens to around a third in our simulation.

**Follow-up:** What's the first thing that's full? **Answer:** Mostly the KV cache memory. After that, waiting requests appear, and TTFT rises.

---

**Question 2: TTFT has risen from 0.6 to 4 seconds, the tokens per second are unchanged. What do you check?**

**Answer:** TTFT consists of waiting and prefill. First waiting requests: are there any, then capacity is missing or the cache memory is full. If not, then prefill: have the prompts got longer, or has the hit rate of the prefix cache dropped, perhaps because somebody has put a date at the beginning of the system prompt? Then the routing: do all go to one copy? And finally, whether a new batch job is running. Because the tokens per second are stable, it isn't the decoding.

**Why it matters:** They check whether you can derive causes from measured values.

**Real example:** The prefix cache hit rate had fallen from 71 to 4%. A team had put the user's name at the top of the prompt.

**Follow-up:** How do you prevent it in future? **Answer:** Hit rate per team on the dashboard with an alarm, and a hint in the documentation: fixed things first, variable things last.

### More questions, short answers

1. **Why limits by tokens?** Because requests differ by a factor of 1,000 in effort.
2. **What's a model alias?** A name behind which the platform can exchange the model.
3. **Why's batch cheaper?** It fills times in which GPUs would otherwise be idle.
4. **What's disaggregation?** Prefill and decode on separate GPUs.

## Quick revision

```text
GPUs = (prefill tokens / prefill capacity + decode tokens / decode capacity) / 0.7 + spare
```

- Gateway: login, token limits, accounting, aliases.
- Routing by prefix and load.
- Scale by waiting, with a reserve.
- Batch fills the gaps.
- Begin with the gateway, not with GPUs.

## Quick self-check

1. 20 requests per second, 500 tokens out each. How many tokens per second does decode have to manage?
2. Why does a too high `max_tokens` use up the limit?
3. After an update, users complain about answers that break off. What was forgotten?

<details>
<summary>Answers</summary>

1. 10,000.
2. The platform reserves the maximum beforehand, because it doesn't know the real length.
3. To let the running streams finish on the old copies before they were stopped.

</details>

## Resources

- [Gateway API inference extension](https://gateway-api-inference-extension.sigs.k8s.io/): routing by model and load in Kubernetes
- [vLLM: production stack](https://github.com/vllm-project/production-stack): router, metrics, scaling
- [LiteLLM](https://docs.litellm.ai/): a gateway to over a hundred providers

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of AI system design.

**Previous:** [9: Design: a document processing pipeline](09_design_document_pipeline.md) · **Next:** [11: Design: a multi-tenant AI product](11_design_multi_tenant_ai_saas.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2015_system_design/topic_02_ai_system_design/10_design_llm_inference.md)*
