# 9: Attention and transformers

**[Topic 3: Transformers](../README.md#topic-3-transformers)** · **Sub-topic 9 of 11** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [8: Training well](../topic_02_deep_learning/08_training_well.md) · **Next:** [10: Tokenizers and generation](10_tokenizers_and_generation.md)

---

## Overview

All large language models are **transformers**. Their core is a single idea: each word looks at all the other words and takes from them what it needs. This is called **attention**. In this sub-topic, you calculate it by hand with small numbers, build a complete block, and then understand why long contexts are expensive and where the KV cache comes from.

**After this sub-topic you can**

- explain query, key and value with an example, and calculate them
- say what multi-head attention, the mask and positions are for
- draw a transformer block and program it
- distinguish encoder, decoder and mixture of experts
- estimate costs from the length of the context

**Why an AI Engineer needs it:** "Explain attention" is the most frequent theory question in interviews for AI positions. And it explains things you notice every day: why twice the context costs more than twice, why caches help, and why instructions in the middle of a long text are sometimes overlooked.

## 1. The problem

"The server rejected the request because **it** was overloaded." What does "it" refer to? The server. "... because **it** was too large." Now it's the request. The meaning of a word depends on the others.

Older networks (RNN, LSTM) read word by word and carried a memory along. That had two disadvantages: early words faded, and nothing could be computed in parallel. The paper "Attention Is All You Need" (2017) turned it around: every word looks directly at every other one, all at the same time.

## 2. Query, key, value

Compare it with a search engine:

- **Query**: what am I looking for? ("it" is looking for a thing that can be overloaded)
- **Key**: what do I offer? ("server": a machine, noun)
- **Value**: what do I pass on if somebody's interested in me?

Each token makes all three from its vector, by three learned matrices. Then:

1. Compare each query with all keys: dot product. High = suits well.
2. Turn the values into shares with softmax. The sum is 1.
3. Take the mixture of the values with these shares.

```python
import numpy as np

def softmax(z, axis=-1):
    e = np.exp(z - z.max(axis=axis, keepdims=True))
    return e / e.sum(axis=axis, keepdims=True)

words = ["server", "rejected", "request", "it", "overloaded"]
#            machine  text  action  state
K = np.array([[4.0,   0.0,  0.0,   1.0],       # server
              [0.0,   0.0,  4.0,   0.0],       # rejected
              [0.0,   4.0,  0.0,   0.0],       # request
              [0.5,   0.5,  0.0,   0.0],       # it
              [1.0,   0.0,  0.0,   4.0]])      # overloaded
query_it = np.array([2.5, 0.8, 0.0, 0.3])      # "it" is looking mainly for a machine here
scores = K @ query_it / np.sqrt(4)
print(dict(zip(words, softmax(scores).round(2).tolist())))
```

```text
{'server': 0.92, 'rejected': 0.01, 'request': 0.03, 'it': 0.01, 'overloaded': 0.03}
```

"It" now consists for the most part of "server". In a real model, nobody has written these numbers. They were learned.

As a formula, which you should be able to write down:

```text
Attention(Q, K, V) = softmax(Q @ K.T / sqrt(d)) @ V
```

**Why divide by the root of d?** With many dimensions, dot products become large, and then softmax gives nearly everything to one word, and the gradients vanish:

```python
rng = np.random.default_rng(0)
for d in (4, 64, 1024):
    q, k = rng.normal(size=d), rng.normal(size=(10, d))
    print(f"d={d:4}  largest share without the root {softmax(k @ q).max():.2f}, with {softmax(k @ q / np.sqrt(d)).max():.2f}")
```

```text
d=   4  largest share without the root 0.20, with 0.15
d=  64  largest share without the root 0.95, with 0.25
d=1024  largest share without the root 1.00, with 0.63
```

```text
"it" asks: which machine is meant?

server       0.92  ##############################################
rejected     0.01
request      0.03  #
it           0.01
overloaded   0.03  #
                   the shares add up to 1

new vector of "it"  =  0.92 x value(server)  +  0.03 x value(request)  +  ...
```

**How to read this diagram**

The sentence is about a server that rejected a request because "it" was overloaded. The model wants to understand the word "it", and it looks at all the words of the sentence.

1. **Each line is a word,** and the number is how much attention "it" pays to it.
2. **"server" gets 0.92.** The model has recognised that "it" means the server.
3. **The others get hardly anything.** All the shares together add up to 1, so more for one means less for the others.
4. **The last line:** the new vector of "it" is a mixture. It consists of 92 percent of the information from "server" and a tiny bit of the others.

After this step, the vector of "it" no longer only means "some thing or other". It carries the meaning of "server" in it. That's all that attention does: words fetch what they need from other words.

## 3. No looking into the future

A language model predicts the next word. In training, it sees whole texts, and it mustn't look at the solution. So all later positions get minus infinity before the softmax (**causal mask**):

```python
import torch
import torch.nn.functional as F

torch.manual_seed(0)
scores = torch.randn(5, 5)
mask = torch.tril(torch.ones(5, 5, dtype=torch.bool))
print(F.softmax(scores.masked_fill(~mask, float("-inf")), dim=-1).numpy().round(2))
```

```text
[[1.   0.   0.   0.   0.  ]
 [0.73 0.27 0.   0.   0.  ]
 [0.63 0.19 0.18 0.   0.  ]
 [0.07 0.04 0.28 0.6  0.  ]
 [0.47 0.17 0.11 0.02 0.23]]
```

Row 1 only sees itself, row 5 all five. This has a wonderful side effect: a text with 1,000 words delivers 1,000 exercises at the same time, one per position.

## 4. Several heads

One search isn't enough: a word would like to know what it refers to, which verb belongs to it, and what tone the text has. So several attentions run side by side, each with smaller vectors (**heads**), and afterwards they're put together:

```python
from torch import nn

class Attention(nn.Module):
    def __init__(self, dim: int, heads: int):
        super().__init__()
        self.heads = heads
        self.qkv = nn.Linear(dim, 3 * dim, bias=False)
        self.out = nn.Linear(dim, dim, bias=False)

    def forward(self, x):                                                   # (batch, time, dim)
        b, t, d = x.shape
        q, k, v = (z.view(b, t, self.heads, d // self.heads).transpose(1, 2) for z in self.qkv(x).chunk(3, dim=-1))
        y = F.scaled_dot_product_attention(q, k, v, is_causal=True)         # (batch, heads, time, dim / heads)
        return self.out(y.transpose(1, 2).reshape(b, t, d))

x = torch.randn(2, 10, 64)
print(Attention(64, 4)(x).shape)                                            # torch.Size([2, 10, 64])
```

Input and output have the same shape. That's why you can stack as many as you like.

`scaled_dot_product_attention` is the formula from above in quick (**FlashAttention**). The result is the same, only the memory is used more cleverly.

```mermaid
flowchart LR
    X["vector of<br/>each token"] --> H1["head 1:<br/>what does it refer to?"]
    X --> H2["head 2:<br/>which verb belongs to it?"]
    X --> H3["head 3:<br/>what tone?"]
    H1 --> C["put side by side,<br/>one more matrix"]
    H2 --> C
    H3 --> C
    C --> Y["new vector"]
```

**How to read this diagram**

Each token's vector is looked at by several heads at the same time. Read it from left to right.

1. **Head 1** perhaps pays attention to what a word refers to.
2. **Head 2** pays attention to which verb belongs to it.
3. **Head 3** pays attention to something else again.
4. **The three results are put side by side,** and one more matrix mixes them into a new vector.

Why isn't one head enough? In a sentence, a word has several relationships at the same time. A single head would have to mix all of them into one number.

The questions in the boxes are only examples. Nobody gives the heads these tasks. They develop them during training, and often it isn't possible to say in words what a head does.

## 5. The block

```mermaid
flowchart TD
    X["x"] --> N1["Norm"] --> A["Attention:<br/>words exchange information"]
    A --> P1["+"]
    X --> P1
    P1 --> N2["Norm"] --> M["MLP:<br/>each word thinks on its own"]
    M --> P2["+"]
    P1 --> P2
    P2 --> Y["to the next block"]
```

**How to read this diagram**

This is one block. A large model consists of many of them on top of each other, for example 32 or 80. Read it from top to bottom.

1. **Norm** brings the numbers into a good range, so that the training stays stable.
2. **Attention:** the words exchange information.
3. **The first plus:** look at the arrow that goes from `x` past everything. The old vector is **added** to the new one. So the block only adds something and doesn't have to reinvent everything.
4. **Norm again, then the MLP:** here each word is processed on its own. A lot of the knowledge about the world is stored there.
5. **The second plus,** again with a shortcut.

These shortcuts are called residual connections. Without them, hardly anything would arrive at the lowest blocks when learning through 80 layers.

```python
class Block(nn.Module):
    def __init__(self, dim: int, heads: int):
        super().__init__()
        self.n1, self.attention = nn.LayerNorm(dim), Attention(dim, heads)
        self.n2, self.mlp = nn.LayerNorm(dim), nn.Sequential(nn.Linear(dim, 4 * dim), nn.GELU(), nn.Linear(4 * dim, dim))

    def forward(self, x):
        x = x + self.attention(self.n1(x))         # residual connection: only a correction is added
        return x + self.mlp(self.n2(x))

class TinyGPT(nn.Module):
    def __init__(self, vocabulary: int, dim=64, heads=4, layers=3, context=32):
        super().__init__()
        self.context = context
        self.token, self.position = nn.Embedding(vocabulary, dim), nn.Embedding(context, dim)
        self.blocks = nn.Sequential(*[Block(dim, heads) for _ in range(layers)])
        self.norm, self.head = nn.LayerNorm(dim), nn.Linear(dim, vocabulary)

    def forward(self, ids):
        x = self.token(ids) + self.position(torch.arange(ids.shape[1]))
        return self.head(self.norm(self.blocks(x)))          # logits for the next token, at every position
```

That's a complete GPT. The large models differ in details: **RMSNorm** instead of LayerNorm, **SwiGLU** instead of GELU, **RoPE** for the positions, and a lot more of everything.

- **Attention** moves information between positions.
- **MLP** processes each position on its own. Most of the weights are here, and much of the factual knowledge.
- **Positions**: attention itself doesn't know any order. "Dog bites man" and "man bites dog" would be the same. That's why the position is added in. RoPE turns the vectors by an angle depending on the position, which also works for longer texts.

## 6. Does it learn?

A small training with letters, in a few seconds on the CPU:

```python
torch.manual_seed(1)
torch.set_num_threads(2)
sentences = ["the server rejected the request. ", "the request was too large. ", "the server was overloaded. ", "the client sent a request. ", "the client was too slow. "]
rng = np.random.default_rng(0)
text = "".join(rng.choice(sentences, 1500))
letters = sorted(set(text))
encode, decode = {c: i for i, c in enumerate(letters)}, dict(enumerate(letters))
data = torch.tensor([encode[c] for c in text])

model = TinyGPT(len(letters))
optimizer = torch.optim.AdamW(model.parameters(), lr=3e-3)
print(sum(p.numel() for p in model.parameters()), "parameters,", len(letters), "different characters")

def sample(n=70):
    ids = torch.tensor([[encode["t"]]])
    for _ in range(n):
        with torch.inference_mode():
            p = model(ids[:, -model.context:])[0, -1].softmax(-1)
        ids = torch.cat([ids, torch.multinomial(p, 1)[None]], dim=1)
    return "".join(decode[i] for i in ids[0].tolist())

for step in range(301):
    start = torch.randint(0, len(data) - 33, (32,))
    batch = torch.stack([data[s:s + 33] for s in start])
    loss = F.cross_entropy(model(batch[:, :-1]).flatten(0, 1), batch[:, 1:].flatten())     # predict the next one
    if step in (0, 50, 300):
        print(f"step {step:3} loss {loss.item():.2f} | {sample()}")
    optimizer.zero_grad(); loss.backward(); optimizer.step()
```

```text
153940 parameters, 20 different characters
step   0 loss 3.19 | twcuehqvjjncdlttg n rvetwljvotoevntdr eeeoussoqvsqo.cdroijsvowodenstceq
step  50 loss 0.49 | the recthe cliequestas w. the s too the client sent was t client arent
step 300 loss 0.14 | t was too large. the server clientent a request. the client was too slo
```

At the start: letter salad. After 300 steps: sentences that sound right, some of which aren't in the training data at all. This is precisely the training of a large language model, only with a millionth of the size.

## 7. Three kinds

| Kind | Sees | For | Examples |
|---|---|---|---|
| **Decoder** | Only the past | Generating text | Nearly all LLMs |
| **Encoder** | Everything, in both directions | Understanding: embeddings, classification, reranking | BERT, ModernBERT |
| **Encoder-decoder** | Input complete, output only the past | Translation, speech recognition | T5, Whisper |

**Mixture of experts (MoE):** instead of one MLP, there are, say, 64, and a small router chooses 2 to 8 for each token. So a model can have 400 billion weights and calculate with only 20 billion per token. In the name, you often see it like this: `35B-A3B` means 35 billion in total, 3 billion active. Quick as a small one, but the memory has to hold all of them.

## 8. What the length costs

Everyone looks at everyone, so with n tokens n x n comparisons:

```python
for n in (1_000, 10_000, 100_000):
    print(f"{n:7,} tokens: {n * n:>17,} comparisons per head and layer")
```

```text
  1,000 tokens:         1,000,000 comparisons per head and layer
 10,000 tokens:       100,000,000 comparisons per head and layer
100,000 tokens:    10,000,000,000 comparisons per head and layer
```

Ten times the length, a hundred times the attention. The MLP part only grows tenfold, so in practice it's in between. Three things alleviate it:

- **KV cache**: when generating, only one token is added each time. The keys and values of all the previous ones are stored and not calculated again ([10: Tokenizers and generation](10_tokenizers_and_generation.md)).
- **Prompt caching**: the provider keeps this cache between your calls, if the beginning is the same. That's why there's a discount ([Caching and model routing](../../06_llm_engineering/topic_03_llm_applications/09_caching_and_model_routing.md)).
- **Fewer keys and values**: with *grouped-query attention*, several heads share them, and other methods compress them. Smaller cache, longer contexts.

The size of the cache:

```python
def kv_cache_gb(tokens, layers, kv_heads, head_dim, bytes_each=2):
    return 2 * tokens * layers * kv_heads * head_dim * bytes_each / 1e9

print("one conversation with 32,000 tokens:", round(kv_cache_gb(32_000, 36, 8, 128), 2), "GB; with 32 heads instead of 8:", round(kv_cache_gb(32_000, 36, 32, 128), 2), "GB")
```

```text
one conversation with 32,000 tokens: 4.72 GB; with 32 heads instead of 8: 18.87 GB
```

A few long conversations at the same time, and the cache is larger than the model. This decides how many users fit onto one GPU ([Serving models with vLLM](../../14_fine_tuning_and_llmops/topic_02_llmops/06_serving_with_vllm.md)).

**Lost in the middle:** the shares of attention add up to 1. In 100,000 tokens, each one gets little on average. Models are trained for long texts, but details in the middle are still overlooked more often than at the beginning and end. That's why good search beats "simply put everything into the prompt" ([Context engineering](../../06_llm_engineering/topic_02_prompts_and_context/05_context_engineering.md)).

## How an AI Engineer uses this

Nobody expects you to write your own attention in production. But this knowledge answers questions like these:

- *"Our prompts are 60,000 tokens long, and the first word takes 9 seconds."* The model has to process the whole prompt first (**prefill**). Put the fixed part at the beginning so that the cache applies. Then it's 1.5 seconds.
- *"Can we take an LLM as an embedding model?"* Decoders only look backwards. For embeddings, models are better that were trained for it.
- *"A model with 120B on two cards, how can that be so quick?"* MoE: only a small part is active.
- *"Why does the model overlook our rule in the middle?"* Put it at the beginning or the end, and shorten the context.

## Common mistakes

- "Attention shows what the model is thinking of." The weights are only one part, and not an explanation.
- Forgetting the position.
- Mixing up active and total parameters in MoE.
- Assuming a context of 1 million tokens is as reliable as one of 10,000.
- Learning the formula by heart without being able to explain Q, K and V.

## Interview questions with answers

**Question 1: Explain self-attention.**

**Answer:** Each token generates three vectors: a query, what it's looking for, a key, what it offers, and a value, what it passes on. The query is compared with all keys through the dot product, divided by the root of the dimension, and turned into shares with softmax. The new representation is the mixture of the values with these shares. So every word gets the information from the context that's relevant for it, regardless of the distance, and all in parallel. In language models, a mask prevents looking at later tokens. Several heads learn different kinds of relationships.

**Why it matters:** The standard question. An example such as "it refers to the server" makes your answer memorable.

**Real example:** I built a small GPT with 150,000 parameters that learned to write sentences in ten seconds. Since then, I can explain each line.

**Follow-up:** What's the complexity? **Answer:** Quadratic in the length for computing, because every token is compared with every other one. When generating with a KV cache, each new token is linear in the length so far.

---

**Question 2: What's the difference between BERT and GPT?**

**Answer:** Both consist of transformer blocks. BERT is an encoder: each token sees the whole sentence, and it was trained by filling in gaps. That's good for understanding: classification, embeddings, reranking. GPT is a decoder: each token only sees the past, and it was trained to predict the next word. That's good for generating. Encoders are small and quick, so in RAG systems, they still do the embeddings and the reranking.

**Why it matters:** It shows whether you know that not everything is an LLM.

**Real example:** Our reranker is an encoder with 300 million parameters. It evaluates 50 candidates in 40 milliseconds. An LLM would need seconds.

**Follow-up:** Why don't people take encoders for chats? **Answer:** They aren't trained to generate from left to right.

### More questions, short answers

1. **Why the root of d?** So that softmax doesn't become extreme and gradients don't vanish.
2. **What does the MLP do in the block?** It processes each position individually. Most of the weights are there.
3. **What's RoPE?** Positions as a rotation of the query and key vectors.
4. **What does `A3B` mean?** 3 billion parameters are active per token.

## Quick revision

```text
softmax(Q @ K.T / sqrt(d)) @ V
block: x + attention(norm(x)), then x + mlp(norm(x))
```

- Mask: no looking into the future.
- Several heads, several kinds of relationships.
- Encoder understands, decoder generates.
- Quadratic in the length. KV cache, prompt cache.

## Quick self-check

1. Why does attention need information about the position?
2. The context doubles. What happens to the comparisons?
3. What's stored in the KV cache, and what not?

<details>
<summary>Answers</summary>

1. The calculation itself doesn't depend on the order. Without a position, a sentence would only be a bag of words.
2. They quadruple.
3. Keys and values of the previous tokens. Queries aren't needed any more after their own step.

</details>

## Resources

- [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/): the best-known explanation with pictures
- [Attention Is All You Need](https://arxiv.org/abs/1706.03762): the paper, now easy to read for you
- [Karpathy: let's build GPT](https://www.youtube.com/watch?v=kCc8FmEb1nY): two hours in which you write a GPT

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Transformers.

**Previous:** [8: Training well](../topic_02_deep_learning/08_training_well.md) · **Next:** [10: Tokenizers and generation](10_tokenizers_and_generation.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2013_ml_and_deep_learning/topic_03_transformers/09_attention_and_transformers.md)*
