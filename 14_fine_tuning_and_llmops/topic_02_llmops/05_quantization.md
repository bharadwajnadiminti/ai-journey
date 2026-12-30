# 5: Quantization

**[Topic 2: LLMOps](../README.md#topic-2-llmops)** · **Sub-topic 5 of 7** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [4: Preference tuning and distillation](../topic_01_fine_tuning/04_alignment_and_distillation.md) · **Next:** [6: Serving models with vLLM](06_serving_with_vllm.md)

---

## Overview

A weight normally takes up 16 bits. With **quantization**, you store it with 8 or 4, and the model becomes two to four times smaller and usually quicker. The surprising thing: the quality hardly suffers. In this sub-topic, you do it yourself with a matrix, and learn the formats that you'll come across on the Hub.

**After this sub-topic you can**

- calculate how much memory a model needs with which number format
- quantize a matrix yourself, and measure the error
- explain why outliers are the problem and what's done against them
- choose between FP8, INT4 (AWQ, GPTQ) and GGUF
- measure whether a quantized model is good enough for you

**Why an AI Engineer needs it:** it often decides whether you need one GPU or four, so 1,000 or 4,000 dollars a month. And whoever wants to try an open model on their laptop only gets it to run with this.

## 1. Number formats

| Format | Bits | Values | Use |
|---|---|---|---|
| FP32 | 32 | Very exact | State of the optimiser |
| **BF16** | 16 | Range like FP32, less exact | Standard for training and running |
| FP16 | 16 | More exact, but a small range | Older cards |
| **FP8** | 8 | Decimal numbers with 8 bits | Standard for fast servers on newer GPUs |
| INT8 | 8 | 256 steps | CPU, older GPUs |
| **INT4, NF4** | 4 | 16 steps | Tight memory, laptops |

```python
def gigabytes(billions, bits): return billions * bits / 8

print(f"{'':10}" + "".join(f"{b:>8} bit" for b in (16, 8, 4)))
for name, size in (("4B", 4), ("27B", 27), ("120B", 120)):
    print(f"{name:10}" + "".join(f"{gigabytes(size, b):>9.1f} GB" for b in (16, 8, 4)))
```

```text
                16 bit       8 bit       4 bit
4B              8.0 GB      4.0 GB      2.0 GB
27B            54.0 GB     27.0 GB     13.5 GB
120B          240.0 GB    120.0 GB     60.0 GB
```

Plus the KV cache for running requests ([Attention and transformers](../../13_ml_and_deep_learning/topic_03_transformers/09_attention_and_transformers.md#8-what-the-length-costs)) and a few percent of overhead. A 27B model with 4 bits (13.5 GB) runs on a card with 24 GB. With 16 bits, you'd need three.

## 2. Quantizing by hand

The simplest way: divide the range into equal steps, and only store the number of the step.

```python
import numpy as np

rng = np.random.default_rng(0)
W = rng.normal(0, 0.02, (512, 512)).astype(np.float32)               # typical weights: small, bell-shaped

def quantize(w, bits, axis=None):
    levels = 2 ** (bits - 1) - 1                                     # 8 bits: 127 to each side
    scale = np.abs(w).max(axis=axis, keepdims=axis is not None) / levels
    return np.round(w / scale).astype(np.int8), scale                # small whole numbers, plus one step size

def error(w, bits, axis=None):
    q, scale = quantize(w, bits, axis)
    return np.linalg.norm(w - q * scale) / np.linalg.norm(w)

q, scale = quantize(W, 4)
print("before", W[0, :4].round(4), "| stored", q[0, :4], "| back", (q * scale)[0, :4].round(4))
for bits in (8, 6, 4, 3, 2):
    print(f"{bits} bits: error {error(W, bits):.1%}")
```

```text
before [ 0.0025 -0.0026  0.0128  0.0021] | stored [0 0 1 0] | back [0.     0.     0.0135 0.    ]
8 bits: error 1.1%
6 bits: error 4.4%
4 bits: error 19.5%
3 bits: error 45.5%
2 bits: error 97.0%
```

With 8 bits, practically nothing is lost. With 4, it's noticeable, and in this simple form too much. Below that, it becomes bad quickly. So 4 bits is the usual limit, and it needs the improvement from the next section.

Why does the model survive an error of several percent in each weight? Because each output is the sum of thousands of weights, and the small errors up and down largely cancel each other out.

```mermaid
flowchart LR
    A["weight, 16 bit<br/>0.0128"] -->|"divide by the step 0.0135,<br/>round"| B["stored, 4 bit<br/>1"] -->|"times the step 0.0135"| C["back<br/>0.0135"]
    A -.->|"small difference:<br/>the loss of quality"| C
```

**How to read this diagram**

This is what happens to a single weight. Read it from left to right.

1. **The original is 0.0128,** stored with 16 bits.
2. **It's divided by the step size 0.0135** and rounded: 0.95 becomes 1. Only this 1 is stored, and 4 bits are enough for that.
3. **When it's needed,** the 1 is multiplied by the step size again: 0.0135.

It was 0.0128, and now it's 0.0135. The dotted arrow shows this small difference. It arises with every weight, and that's the loss of quality.

Why does it still work? The differences go sometimes up and sometimes down, and over billions of weights, most of them cancel each other out. The step size decides everything: the smaller it is, the more precise. What makes it large is in the next section.

## 3. Outliers are the problem

The largest value determines the step size. A single outlier, and nearly nothing is left for all the others:

```python
W2 = W.copy()
W2[3, 7] = 1.0                                                       # one value 50 times as large
print("without an outlier   ", f"{error(W, 4):.1%}")
q, s = quantize(W2, 4)
rest = np.ones_like(W2, bool); rest[3, 7] = False
print("with one, the others", f"{np.linalg.norm((W2 - q * s)[rest]) / np.linalg.norm(W2[rest]):.1%}", "| one step is now", round(float(s), 3))

def grouped(w, bits, size):
    q, s = quantize(w.reshape(-1, size), bits, axis=1)
    return (q * s).reshape(w.shape)

for size in (512, 128, 32):
    back = grouped(W2, 4, size)
    print(f"own step size per {size:3} weights: {np.linalg.norm((W2 - back)[rest]) / np.linalg.norm(W2[rest]):.1%}")
```

```text
without an outlier    19.5%
with one, the others 99.9% | one step is now 0.143
own step size per 512 weights: 14.3%
own step size per 128 weights: 12.0%
own step size per  32 weights: 9.8%
```

One step is now seven times as large as an ordinary weight, so nearly all of them are rounded to 0. The whole matrix is destroyed by one number.

The solution: a step size of its own for each small **group** (often 32 or 128 weights). It costs a little additional memory, and the damage remains local. All good methods do this.

The better known ones go further:

- **AWQ**: protects the weights that are particularly important with real activations.
- **GPTQ**: compensates the error of one weight by adjusting the following ones.
- **NF4** (in QLoRA): steps that aren't evenly distributed, but like the weights themselves.

These use a few hundred example texts (**calibration**). Take texts that resemble your use, also in the right language.

```text
without an outlier       the 15 steps cover the range in which the weights lie

   -0.08 |--|--|--|--|--|--|--|--|--|--|--|--|--|--| 0.08
                    . .:.::::::.:. .                          many different steps are used

with one outlier of 1.0  the same 15 steps now have to reach as far as 1.0

   -1.0  |--------|--------|--------|--------|--------|  1.0
                               :::                        o   all the others land on step 0

in groups of 32          each group has its own step, the outlier only spoils its own group
```

**How to read this diagram**

With 4 bits, there are only about 15 steps. The question is how large a range they have to cover.

1. **Without an outlier:** all the weights lie between -0.08 and 0.08. The 15 steps lie close together, and each weight finds one that fits well.
2. **With one outlier of 1.0:** now the same 15 steps have to reach from -1 to 1. They lie far apart. All the normal weights are so small in comparison that they fall on step 0. Their differences are gone, because of one single number.
3. **In groups of 32:** every 32 weights get a step size of their own. The outlier now only spoils its own group. The other groups stay precise.

The third one is the trick that nearly all methods of today are based on. If you see "group size 32" or "128" in the settings, this is what's meant.

## 4. What do you gain?

**Memory:** clear.

**Speed:** when generating, all the active weights have to be read once per token. What limits this is the memory bandwidth:

```python
def tokens_per_second(size_gb, bandwidth_gb_s): return bandwidth_gb_s / size_gb

for device, bandwidth in (("laptop, DDR5", 90), ("Mac with a lot of bandwidth", 400), ("data centre GPU", 3300)):
    print(f"{device:28}" + "  ".join(f"{b} bit: {tokens_per_second(gigabytes(8, b), bandwidth):6.0f}" for b in (16, 8, 4)))
```

```text
laptop, DDR5                16 bit:      6  8 bit:     11  4 bit:     22
Mac with a lot of bandwidth 16 bit:     25  8 bit:     50  4 bit:    100
data centre GPU             16 bit:    206  8 bit:    412  4 bit:    825
```

(Upper limit for a single conversation with an 8B model.) Half as large = twice as quick. With MoE models, only the active part counts, that's why they run surprisingly well on laptops.

With many users at the same time, the computing power also plays a role, and there, FP8 is often the best choice, because GPUs have their own circuits for it.

## 5. The formats on the Hub

| In the name | What it is | Runs with |
|---|---|---|
| `-FP8` | 8 bit decimal | vLLM, SGLang |
| `-AWQ`, `-GPTQ`, `-INT4` | 4 bit for GPUs | vLLM, transformers |
| `-GGUF`, with `Q4_K_M`, `Q8_0` | For CPU, Mac and small GPUs | llama.cpp, Ollama, LM Studio |
| `-MLX-4bit` | For Apple chips | MLX, LM Studio |
| bitsandbytes | Quantizes when loading | transformers, QLoRA |

Reading `Q4_K_M`: 4 bits, method K, medium size. It's the recommended beginning for GGUF. `Q8_0` is practically without loss.

```shell
uv add llmcompressor
ollama run qwen3:8b
```

The first line installs the tool with which you make your own FP8 version for vLLM. The second one runs a finished GGUF model on your own computer.

Some models are trained with quantization in mind (**QAT**). At 4 bits, they're clearly better than ones compressed afterwards. Look for "QAT" on the model page.

## 6. How much worse does it get?

Rules of thumb from many measurements:

| | Quality | |
|---|---|---|
| FP8, INT8 | Practically the same | Take it without hesitation, but measure |
| 4 bit, good method | 1 to 3 points less | Often fine |
| 3 bit and less | Clearly worse | Only if nothing else is possible |

The average hides where it happens. Particularly sensitive are: long calculations, code, rare languages, long contexts and exact formats. So measure **your** task ([Why evals, and error analysis](../../08_evals_and_observability/topic_01_measuring_quality/01_why_evals.md)).

An important comparison that many forget: with 16 GB of memory, would you rather have a 27B model with 4 bits or an 8B model with 16? Nearly always, **the larger, compressed one** is better.

```python
options = [("27B, 4 bit", 13.5, 0.87), ("27B, 8 bit", 27.0, 0.89), ("8B, 16 bit", 16.0, 0.79), ("8B, 4 bit", 4.0, 0.77)]
for limit in (6, 18, 40):
    fits = [o for o in options if o[1] * 1.2 <= limit]               # 20% room for the cache
    print(f"{limit} GB:", max(fits, key=lambda o: o[2])[0])
```

```text
6 GB: 8B, 4 bit
18 GB: 27B, 4 bit
40 GB: 27B, 8 bit
```

(The quality values here are invented: enter your own.)

## 7. The cache can be compressed as well

The KV cache is often larger than the model. It can also be stored with 8 bits, and many servers can do it. This doubles the number of simultaneous conversations.

For **embeddings**, the same applies: with INT8 per number or even only one bit, plus a second, exact ordering of the best 100, one saves up to 97% of the memory in the vector database ([Vector databases](../../07_rag/topic_01_retrieval_basics/04_vector_databases.md)).

## How an AI Engineer uses this

A hospital wants an assistant that runs completely in its own building. Available: a server with two cards of 24 GB each.

You compare three possibilities with 150 test questions from everyday life in the hospital:

- **8B in 16 bit** on one card: 71%.
- **27B in FP8** across both cards: 88%. But hardly any room for the cache, only two users at the same time.
- **27B in 4 bit (AWQ)** on one card: 86%. 10 GB for the cache, and the second card for a second copy. 14 users at the same time.

You look at where the 2 points are lost: in 5 of 150 questions, all with calculations of dosages. "The model should never calculate those anyway," says the pharmacist. So a tool takes over the calculation, and both versions are at 90%.

AWQ it is. In the document, you write down the measured difference, the five cases and the solution. The next colleague won't have to ask why it's "only" 4 bits.

## Common mistakes

- "4 bit is 4 times worse."
- Only looking at public rankings and not at your own task.
- Forgetting the memory for the cache.
- A GGUF file in vLLM for many users.
- Calibrating with English texts and using it in Hindi.
- Comparing a quantized model with other sampling values or another template.

## Interview questions with answers

**Question 1: What's quantization, and what does it cost?**

**Answer:** Weights are stored with fewer bits, for example as whole numbers with 4 or 8 bits, plus a step size per small group. This makes the model two to four times smaller and usually quicker, because the memory bandwidth limits generating. 8 bits are practically without loss, 4 bits with a good method cost a few points. Outliers are difficult, that's why there are group step sizes and methods such as AWQ and GPTQ, which use example data. I always measure with my own task, because calculations, code and rare languages suffer most.

**Why it matters:** It's asked as soon as open models are mentioned.

**Real example:** 27B in 4 bit beat 8B in 16 bit by 15 points, on the same card.

**Follow-up:** FP8 or INT4 for a server with many users? **Answer:** FP8 if it fits, because the GPU can calculate with it directly. INT4 if it creates room for the cache or saves a second card.

---

**Question 2: Which GPU do you need for a model with 27 billion parameters?**

**Answer:** Weights: 54 GB in 16 bit, 27 in FP8, 13.5 in 4 bit. On top of that comes the KV cache, depending on the number of users and the context, say 10 to 30 GB, and some overhead. So with 4 bits, a card with 24 GB for a few users, with FP8 one with 48 or 80 GB for many. Then I check the speed through the bandwidth, and measure with a load test before we buy anything.

**Why it matters:** They'd like to see you calculate in your head.

**Real example:** We'd only counted the weights. With 20 users, the cache was full, and requests waited. Half the context length solved it.

**Follow-up:** And if it's an MoE with 35B-A3B? **Answer:** The memory has to hold all 35 billion, but per token, only 3 billion are read. So quick, but not small.

### More questions, short answers

1. **BF16 or FP16?** BF16 has the larger range, so there are fewer overflows.
2. **What's calibration?** Example texts with which the method recognises the important weights.
3. **What does `Q4_K_M` mean?** GGUF, 4 bits, a method with mixed precision, medium size.
4. **What's QAT?** The model was already trained with the later quantization.

## Quick revision

```text
GB = billions x bits / 8        + KV cache + overhead
```

- 8 bits practically without loss, 4 bits usually fine.
- Step size per group against outliers.
- FP8 for servers, AWQ for tight GPUs, GGUF for laptops.
- Better large and compressed than small and exact.
- Measure your own task.

## Quick self-check

1. A model with 70 billion parameters in 4 bit: how many GB of weights?
2. Why does one single outlier harm a whole matrix?
3. Generating becomes twice as quick with half the bits. Why?

<details>
<summary>Answers</summary>

1. 35 GB.
2. It determines the step size. The other values then only have a few steps left.
3. For each token, all the active weights are read. With half the size, that takes half as long.

</details>

## Resources

- [Hugging Face: quantization overview](https://huggingface.co/docs/transformers/quantization/overview): methods in comparison
- [A visual guide to quantization](https://newsletter.maartengrootendorst.com/p/a-visual-guide-to-quantization): many good pictures
- [llm-compressor](https://github.com/vllm-project/llm-compressor): making your own versions for vLLM

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of LLMOps.

**Previous:** [4: Preference tuning and distillation](../topic_01_fine_tuning/04_alignment_and_distillation.md) · **Next:** [6: Serving models with vLLM](06_serving_with_vllm.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2014_fine_tuning_and_llmops/topic_02_llmops/05_quantization.md)*
