# 6: Serving models with vLLM

**[Topic 2: LLMOps](../README.md#topic-2-llmops)** · **Sub-topic 6 of 7** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [5: Quantization](05_quantization.md) · **Next:** [7: The LLMOps lifecycle](07_llmops_lifecycle.md)

---

## Overview

An open model that answers one user on your laptop isn't yet a service. For 200 users at the same time, you need a server that packs requests together cleverly and manages the memory. **vLLM** is the most widely used one. In this sub-topic, you understand why it's 20 times quicker than `model.generate`, set it up, and calculate how many users fit onto one GPU.

**After this sub-topic you can**

- explain continuous batching and paged KV caches
- start vLLM and talk to it with the OpenAI client
- calculate the number of simultaneous requests
- weigh latency against throughput
- decide whether your own server is worthwhile

**Why an AI Engineer needs it:** companies with sensitive data or a lot of traffic run models themselves. "How would you serve an LLM?" is a favourite question in system design ([Design: an LLM inference platform](../../15_system_design/topic_02_ai_system_design/10_design_llm_inference.md)).

## 1. Why not one after the other?

A GPU can calculate thousands of things at the same time. With a single conversation, it's 95% bored, because it's waiting for memory. If you process 32 conversations together, each step takes hardly any longer, and you get 32 tokens instead of one.

The simple way (**static batching**): collect 8 requests, calculate, wait until **all** are finished. But one answer has 20 tokens and another 800. Seven places are empty most of the time.

**Continuous batching**: after each token, it's checked who's finished. Their place goes immediately to the next one waiting.

```mermaid
flowchart LR
    subgraph S["Static: everyone waits for the longest"]
        S1["A ####............"]
        S2["B ################"]
        S3["C ##.............."]
    end
    subgraph C["Continuous: places are reused"]
        C1["A ####D########E##"]
        C2["B ################"]
        C3["C ##F#####G#######"]
    end
```

**How to read this diagram**

Each line is a place on the graphics card, and time runs to the right. `#` means "is writing", and a dot means "is empty".

1. **Upper box, static:** A, B and C start together. A is finished after 4 steps and C after 2. But the next ones can only begin when B, the longest one, is finished as well. The dots are paid for, but nobody uses them.
2. **Lower box, continuous:** as soon as A is finished, D moves into its place, and later E. After C come F and then G.

In the same time, three requests are completed at the top, and seven at the bottom, on the same card.

It's called **continuous batching**. You don't have to do anything for it, because vLLM does it by itself. But it's the reason why you shouldn't build your own little server around `model.generate()`.

```python
import random

rng = random.Random(0)
lengths = [rng.choice([20, 40, 60, 100, 400, 800]) for _ in range(200)]        # tokens per answer

def one_by_one(lengths): return sum(lengths)

def static(lengths, places):
    return sum(max(lengths[i:i + places]) for i in range(0, len(lengths), places))

def continuous(lengths, places):
    waiting, running, steps = list(lengths)[::-1], [], 0
    while waiting or running:
        while waiting and len(running) < places:
            running.append(waiting.pop())
        steps += 1
        running = [r - 1 for r in running if r > 1]
    return steps

total = sum(lengths)
for name, steps in (("one by one", one_by_one(lengths)), ("static, 32 places", static(lengths, 32)), ("continuous, 32 places", continuous(lengths, 32))):
    print(f"{name:22} {steps:6} steps, {total / steps:5.1f} tokens per step")
```

```text
one by one              46980 steps,   1.0 tokens per step
static, 32 places        5600 steps,   8.4 tokens per step
continuous, 32 places    1940 steps,  24.2 tokens per step
```

The places are used nearly all the time. That's most of the magic.

## 2. The memory decides

Each running conversation needs its KV cache. How many fit?

```python
def concurrent(gpu_gb, weights_gb, layers, kv_heads, head_dim, tokens_per_conversation, use=0.9, kv_bytes=2):
    free = gpu_gb * use - weights_gb
    per_token = 2 * layers * kv_heads * head_dim * kv_bytes                 # key and value
    return round(free, 1), round(per_token / 1e6, 3), int(free * 1e9 / (per_token * tokens_per_conversation))

for name, weights in (("16 bit", 16), ("FP8", 8)):
    for tokens in (2_000, 16_000):
        free, mb, n = concurrent(24, weights, 36, 8, 128, tokens)
        print(f"8B in {name:6}, {tokens:6} tokens each: {free:4} GB free, {mb} MB per token, {n:3} conversations")
```

```text
8B in 16 bit,   2000 tokens each:  5.6 GB free, 0.147 MB per token,  18 conversations
8B in 16 bit,  16000 tokens each:  5.6 GB free, 0.147 MB per token,   2 conversations
8B in FP8   ,   2000 tokens each: 13.6 GB free, 0.147 MB per token,  46 conversations
8B in FP8   ,  16000 tokens each: 13.6 GB free, 0.147 MB per token,   5 conversations
```

Two levers can be seen: a compressed model makes room for the cache ([5: Quantization](05_quantization.md)), and short contexts are worth a lot.

In the past, a server reserved the maximum length for each conversation, and most of it remained unused. vLLM's idea, **PagedAttention**, comes from operating systems: the cache is divided into small blocks that are only allocated when they're needed. In addition, conversations with the **same beginning** can share blocks:

**Prefix caching:** if 100 users have the same system prompt of 3,000 tokens, it's calculated once and stored once. So, as with the API providers: the fixed part at the front, the variable one at the back.

```text
card with 24 GB, 10% kept free, conversations of 2,000 tokens each

16 bit    [ model 16 GB ################################ | 5.6 GB: 18 conversations | free ]
FP8       [ model 8 GB  ################ | 13.6 GB: 46 conversations              | free ]
```

**How to read this diagram**

Both lines are the same card with 24 GB. What's left after the model is loaded is used for the conversations.

1. **Model with 16 bits:** it needs 16 GB. 5.6 GB are left. A conversation with 2,000 tokens takes up a certain amount in the KV cache, and so 18 conversations fit at the same time.
2. **Model in FP8:** it needs only 8 GB. 13.6 GB are left, enough for 46 conversations.

So half the model size doesn't mean twice as many users, but here about two and a half times as many, because **all** of the memory that's gained goes to the conversations.

It works in the other direction too: if you allow conversations with 32,000 tokens instead of 2,000, only one or two fit in the upper case. So set the maximum length to what you really need.

## 3. Starting it

```shell
docker run --gpus all -p 8000:8000 -v hf:/root/.cache/huggingface --ipc=host vllm/vllm-openai:VERSION --model Qwen/Qwen3.8-27B --revision COMMIT --served-model-name chat --max-model-len 16384 --gpu-memory-utilization 0.90 --max-num-seqs 64 --enable-auto-tool-choice --tool-call-parser PARSER_FOR_THIS_MODEL --reasoning-parser PARSER_FOR_THIS_MODEL --api-key YOUR_OWN_KEY
```

Replace the words in capital letters. The page of the model tells you which parsers fit. Everything after the name of the image belongs to vLLM and not to Docker:

| Setting | What it does |
|---|---|
| `--max-model-len` | Longest conversation. Smaller = more at the same time |
| `--gpu-memory-utilization` | How much of the GPU vLLM may take (default 0.9) |
| `--max-num-seqs` | Upper limit of simultaneous conversations |
| `--tensor-parallel-size` | Distributes one model across several GPUs |
| `--enable-lora` | Several LoRA additions on one base model |
| `--tool-call-parser` | Translates the model's own form for tools into the API's form |

From then on, it speaks the same language as OpenAI, so your code stays the same ([Open models](../../06_llm_engineering/topic_03_llm_applications/11_open_models.md)):

```python
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8123/v1", api_key="local")            # for real: http://vllm:8000/v1
answer = client.chat.completions.create(model="chat", messages=[{"role": "user", "content": "How many days of leave?"}], max_tokens=200)
print(type(answer.choices[0].message.content).__name__, answer.usage.total_tokens > 0)
```

```text
str True
```

(Here, our local stand-in answers.) Structured output works too: vLLM only lets through tokens that fit the schema ([Tokenizers and generation](../../13_ml_and_deep_learning/topic_03_transformers/10_tokenizers_and_generation.md#7-enforcing-structure)).

## 4. Latency or throughput

Four numbers that you have to know:

- **TTFT**: time to the first token. Prefill plus waiting.
- **ITL**: time between two tokens. People read around 5 to 10 tokens per second, so over 20 feels fluent.
- **Throughput**: tokens per second for all together. It determines the costs.
- **Goodput**: requests per second that keep the promised times. That's what counts.

More conversations at the same time raise the throughput and slow down each individual one:

```python
def load(users, base_ms=12, per_user_ms=0.35, places=64):
    active = min(users, places)
    itl = base_ms + per_user_ms * active
    return active, 1000 / itl, active * 1000 / itl, max(0, users - places)

print("users  tokens/s each  tokens/s all  waiting")
for users in (1, 8, 32, 64, 128):
    active, each, all_, waiting = load(users)
    print(f"{users:5}  {each:13.0f}  {all_:12.0f}  {waiting:7}")
```

```text
users  tokens/s each  tokens/s all  waiting
    1             81            81        0
    8             68           541        0
   32             43          1379        0
   64             29          1860        0
  128             29          1860       64
```

(A model of the behaviour. Measure your own values.) From 64 on, new ones wait. For chat, you limit it lower, for nightly batches, you use everything.

**Measure** with the tool that comes with it, with lengths as in your operation:

```shell
vllm bench serve --model chat --base-url http://localhost:8000 --dataset-name random --random-input-len 3000 --random-output-len 300 --request-rate 5 --num-prompts 500
```

Raise `request-rate` until the p95 of the TTFT exceeds your limit. That's your capacity.

## 5. More speed

- **Chunked prefill**: long prompts are processed in pieces, so that the others don't falter meanwhile.
- **Speculative decoding**: a small model suggests, the large one checks. Good with few users.
- **Prefill and decode on separate GPUs**: for large installations.
- **Several copies**: a load balancer in front. Best one that sends conversations with the same beginning to the same copy, so that the prefix cache applies.

## 6. Operation

- **Metrics** at `/metrics` for Prometheus: running and waiting requests, use of the cache, TTFT, hits of the prefix cache. Scale by **waiting requests**, not by GPU use: that's always near 100%.
- **Starting takes minutes**, because of the loading. So store the model near the GPU, use a startupProbe ([Kubernetes concepts](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/06_kubernetes_concepts.md#5-three-probes)), and keep one spare copy.
- **In front of it** a gateway of your own: login, limits per customer, logging. `--api-key` alone is one key for all, and not all paths are protected by it. Never put vLLM openly on the internet.
- **Fix the version** of the server and model. After each update, evals again.
- **A fallback** to an API, if the GPU fails.

**Alternatives:** **SGLang** (similar, strong with shared beginnings), **TensorRT-LLM** (NVIDIA, quick, more effort), **llama.cpp and Ollama** (for one's own computer), and managed ones (Bedrock, SageMaker, Together and others).

## 7. Your own server or an API?

```python
def own_price_per_million(gpu_dollars_hour, tokens_per_second, utilisation):
    return gpu_dollars_hour / (tokens_per_second * 3600 * utilisation) * 1e6

for utilisation in (1.0, 0.3, 0.05):
    print(f"busy {utilisation:4.0%}: {own_price_per_million(2.50, 1_800, utilisation):6.2f} dollars per million output tokens")
```

```text
busy 100%:   0.39 dollars per million output tokens
busy  30%:   1.29 dollars per million output tokens
busy   5%:   7.72 dollars per million output tokens
```

The whole calculation depends on the **utilisation**. An API only costs money when somebody asks. A GPU also costs money at three in the morning. For a company with users during the working day, 15 to 25% is typical.

**In favour of your own server:** data may not leave the building, very even high load, own LoRA models, independence from providers.
**Against it:** little or irregular traffic, no team for operation, the need for the best models.

## How an AI Engineer uses this

An insurance company wants to summarise 400,000 letters a month, in its own data centre. One GPU with 80 GB is available.

You measure 200 real letters: 2,800 tokens in, 250 out. You start vLLM with a 27B model in FP8:

- First test, default settings, everything at once: 6 letters per second, TTFT 14 seconds. For a nightly batch, that doesn't matter at all.
- 400,000 letters at 6 per second: 18.5 hours a **month**. The GPU is only busy 2.6% of the time.

So the question becomes: what else can it do? During the day, the assistant for 300 employees runs on it. You limit `max-model-len` to 16,000, and give the batch job low priority (`--scheduling-policy priority`), so that chats go first.

The test with both: chats have a TTFT of 0.9 seconds at p95, and the batch is still finished overnight. One card, two products, and a utilisation of around 25%. For letters alone, an API would have been cheaper, but the letters contain health data, and that decided it.

## Common mistakes

- `transformers` or Ollama as a server for hundreds of users.
- `max-model-len` at the maximum "to be on the safe side".
- Measuring with one user and then multiplying.
- Scaling by GPU use.
- Changing text at the beginning of the prompt (date, name), so that the prefix cache never applies.
- Calculating costs with 100% utilisation.
- vLLM without a gateway on the internet.

## Interview questions with answers

**Question 1: Why is vLLM so much quicker than a simple loop?**

**Answer:** Two ideas. Continuous batching: the batch is put together anew after each token, so finished ones make room immediately and the GPU is always full. And PagedAttention: the KV cache is managed in small blocks like the memory of an operating system, so hardly anything is wasted, more conversations fit in, and the same beginnings are only stored once. On top come optimised kernels and FP8. A single request hardly becomes quicker. What rises is the throughput.

**Why it matters:** The last two sentences show that you've understood it.

**Real example:** From 40 tokens per second with a loop to 1,900 in total with 64 simultaneous conversations, on the same GPU.

**Follow-up:** What limits the number of conversations? **Answer:** The memory for the KV cache. So model size, context length and the number of KV heads.

---

**Question 2: Should we run a model ourselves or use an API?**

**Answer:** I calculate with a realistic utilisation. At 20%, a token on your own GPU costs five times as much as at full load. For small or varying traffic, the API is nearly always cheaper and better. Your own server is worthwhile if data have to stay in the building, the load is high and even, or if we have our own adaptations. Then the operation counts too: monitoring, updates, a replacement if the GPU fails. Because vLLM speaks the OpenAI interface, we can begin with an API and change later.

**Why it matters:** Whoever only names "costs" hasn't calculated with the utilisation.

**Real example:** Calculation at full load: 0.39 dollars per million. With our real use of 5%: 7.72. The API cost 0.50.

**Follow-up:** How can the utilisation be improved? **Answer:** Batch jobs at night, several teams on one platform, several LoRA additions on one base model.

### More questions, short answers

1. **What's TTFT?** Time to the first token: waiting plus prefill.
2. **What does prefix caching do?** Beginnings of prompts that are the same are only calculated once.
3. **By what do you scale?** Waiting requests or the use of the KV cache.
4. **What does `tensor-parallel-size` do?** Distributes one model across several GPUs.

## Quick revision

- Continuous batching: refill places after each token.
- Paged KV cache, common beginnings shared.
- Memory limits: free GB / (MB per token x length).
- TTFT, ITL, throughput, goodput.
- Costs depend on the utilisation.
- Gateway in front, fixed versions, fallback.

## Quick self-check

1. The context limit is halved. What happens to the number of possible conversations?
2. The GPU shows 98%. Do you need a second one?
3. Your system prompt begins with "Today is ...". What's the problem?

<details>
<summary>Answers</summary>

1. It can about double, because each one needs at most half the cache.
2. That can't be said from it. Look at waiting requests and TTFT.
3. Every day a new beginning, or with the time, with each request. The prefix cache no longer applies. Put it at the end.

</details>

## Resources

- [vLLM documentation](https://docs.vllm.ai/): all settings and supported models
- [Efficient memory management for LLM serving with PagedAttention](https://arxiv.org/abs/2309.06180): the paper
- [Continuous batching explained](https://www.anyscale.com/blog/continuous-batching-llm-inference): with measurements

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of LLMOps.

**Previous:** [5: Quantization](05_quantization.md) · **Next:** [7: The LLMOps lifecycle](07_llmops_lifecycle.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2014_fine_tuning_and_llmops/topic_02_llmops/06_serving_with_vllm.md)*
