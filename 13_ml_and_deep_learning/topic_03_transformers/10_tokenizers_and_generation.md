# 10: Tokenizers and generation

**[Topic 3: Transformers](../README.md#topic-3-transformers)** · **Sub-topic 10 of 11** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [9: Attention and transformers](09_attention_and_transformers.md) · **Next:** [11: Hugging Face basics](11_hugging_face_basics.md)

---

## Overview

A model doesn't read letters, and it doesn't write words. Before it, there's the **tokenizer**, which turns text into numbers, and behind it the **sampling**, which chooses the next token from probabilities. In this sub-topic, you build both, and the KV cache as well. After that, you know why Hindi costs more than English, what temperature really does, and why the first word takes longest.

**After this sub-topic you can**

- program BPE, the method of most tokenizers
- explain why numbers, code and Indian languages need more tokens
- apply temperature, top-k, top-p and min-p, and say what they're for
- explain the KV cache, prefill and decode with measured times
- understand how structured output is enforced

**Why an AI Engineer needs it:** tokens are your bill and your waiting time. And with open models, you set the sampling yourself. Wrong values make a good model look bad.

## 1. Why not letters or words?

- **Letters**: a tiny vocabulary, but very long sequences, so expensive.
- **Whole words**: short sequences, but millions of words, and unknown ones ("ChatGPTs", typing mistakes) don't exist.
- **Parts of words** (subwords): the compromise. Frequent words are one token, rare ones are put together from parts.

## 2. BPE by hand

**Byte pair encoding** begins with single characters and merges the most frequent pair again and again:

```python
from collections import Counter

def train_bpe(text: str, merges: int):
    words = Counter(tuple(" " + w) for w in text.split())
    rules = []
    for _ in range(merges):
        pairs = Counter()
        for word, n in words.items():
            for a, b in zip(word, word[1:]):
                pairs[a, b] += n
        if not pairs:
            break
        best = max(pairs, key=lambda p: (pairs[p], p))
        rules.append(best)
        words = Counter({merge(w, best): n for w, n in words.items()})
    return rules

def merge(word, pair):
    out, i = [], 0
    while i < len(word):
        if word[i:i + 2] == pair:
            out.append(word[i] + word[i + 1]); i += 2
        else:
            out.append(word[i]); i += 1
    return tuple(out)

def tokenize(text, rules):
    tokens = []
    for w in text.split():
        word = tuple(" " + w)
        for r in rules:
            word = merge(word, r)
        tokens += word
    return tokens

corpus = "the token the tokens the tokenizer tokenizes the text the model reads tokens the model writes tokens " * 20
rules = train_bpe(corpus, 25)
print(rules[:6])
print(tokenize("the tokens", rules), tokenize("the tokenizer modelled", rules), tokenize("zebra", rules))
```

```text
[(' ', 't'), ('o', 'k'), ('ok', 'e'), ('oke', 'n'), ('h', 'e'), (' t', 'oken')]
[' the', ' tokens'] [' the', ' tokenize', 'r', ' model', 'l', 'e', 'd'] [' ', 'ze', 'b', 'r', 'a']
```

`the` and `tokens` are one token each (with the space in front of them, as with real models). `modelled` is put together from parts that it knows. `zebra` falls apart into nearly single letters, but it **works**. There are no unknown words.

Real tokenizers do the same with bytes instead of characters, on enormous amounts of text, and with 100,000 to 260,000 entries.

## 3. What follows from it

**Languages:** the vocabulary was learned from text that's mostly English. What was rare falls into small pieces:

```python
from tokenizers import Tokenizer, models, pre_tokenizers, trainers

english = ["the leave policy applies to all employees of the company", "please send the invoice to the customer", "the server is running and the request is being processed"] * 200
hindi = ["कर्मचारियों को छुट्टी मिलती है"] * 4
tok = Tokenizer(models.BPE())
tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=True)
tok.train_from_iterator(english + hindi, trainers.BpeTrainer(vocab_size=420, initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), show_progress=False))
for text in ("the leave policy applies to all employees", "सभी कर्मचारियों पर छुट्टी नीति लागू होती है"):
    ids = tok.encode(text).ids
    print(f"{len(text):3} characters, {len(ids):3} tokens | {text}")
```

```text
 41 characters,   7 tokens | the leave policy applies to all employees
 43 characters,  42 tokens | सभी कर्मचारियों पर छुट्टी नीति लागू होती है
```

The same statement, many times the tokens. With today's big models, the difference is much smaller, because their vocabulary contains many languages, but Hindi, Tamil or Telugu often still need 1.5 to 3 times as many as English. That means: more expensive, slower, less room in the context. **Measure it with your own texts and your model**, for example with the provider's token counter ([Tokens, cost and latency](../../06_llm_engineering/topic_01_llm_foundations/03_tokens_cost_latency.md)).

**Numbers:** `1234567` becomes, for example, `123`, `456`, `7`. The model doesn't see the digits as a number. That's one reason for calculation mistakes. Let it use a tool.

**Letters:** "How many r's are there in strawberry?" was difficult for a long time, because the model sees two or three tokens and not ten letters.

**Spaces and code:** indentation costs tokens. JSON with many quotation marks too.

**Different models, different tokenizers.** So you can't transfer the number of tokens from one provider to another.

**Special tokens** mark roles and ends, for example `<|im_start|>` and `<|im_end|>`. With open models, the **chat template** puts them in. A missing or wrong template is the most frequent reason why an open model answers strangely ([11: Hugging Face basics](11_hugging_face_basics.md)).

## 4. From logits to a token

The model gives a number for each entry of the vocabulary. What next?

```python
import numpy as np

words = ["Mumbai", "Delhi", "Pune", "Chennai", "banana"]
logits = np.array([3.0, 2.6, 1.5, 1.0, -2.0])

def probabilities(logits, temperature=1.0, top_k=None, top_p=None, min_p=None):
    z = logits / temperature
    p = np.exp(z - z.max()); p /= p.sum()
    keep = np.ones(len(p), bool)
    order = p.argsort()[::-1]
    if top_k: keep[order[top_k:]] = False
    if top_p:
        before = np.r_[0, p[order].cumsum()[:-1]]          # sum of all the more probable ones
        keep[order[before >= top_p]] = False
    if min_p: keep &= p >= min_p * p.max()
    p = np.where(keep, p, 0)
    return p / p.sum()

for name, options in (("temperature 1", {}), ("temperature 0.3", {"temperature": 0.3}), ("temperature 2", {"temperature": 2}),
                      ("top_k 2", {"top_k": 2}), ("top_p 0.9", {"top_p": 0.9}), ("min_p 0.2", {"min_p": 0.2})):
    print(f"{name:16}", dict(zip(words, probabilities(logits, **options).round(2).tolist())))
```

```text
temperature 1    {'Mumbai': 0.49, 'Delhi': 0.33, 'Pune': 0.11, 'Chennai': 0.07, 'banana': 0.0}
temperature 0.3  {'Mumbai': 0.79, 'Delhi': 0.21, 'Pune': 0.01, 'Chennai': 0.0, 'banana': 0.0}
temperature 2    {'Mumbai': 0.36, 'Delhi': 0.3, 'Pune': 0.17, 'Chennai': 0.13, 'banana': 0.03}
top_k 2          {'Mumbai': 0.6, 'Delhi': 0.4, 'Pune': 0.0, 'Chennai': 0.0, 'banana': 0.0}
top_p 0.9        {'Mumbai': 0.53, 'Delhi': 0.35, 'Pune': 0.12, 'Chennai': 0.0, 'banana': 0.0}
min_p 0.2        {'Mumbai': 0.53, 'Delhi': 0.35, 'Pune': 0.12, 'Chennai': 0.0, 'banana': 0.0}
```

- **Greedy** (temperature 0): always the most probable one. Reproducible, but tends towards repetition.
- **Temperature**: below 1 makes it more certain, above 1 more varied. It doesn't create knowledge, and temperature 0 doesn't prevent invented facts.
- **top_k**: only the k best.
- **top_p** (nucleus): as many as are necessary to reach the sum p. Adapts: few when certain, many when uncertain.
- **min_p**: everything that has at least this share of the best one.

**Why cut off at all?** "banana" has a probability of 0.3%. With an answer of 500 tokens, something with 0.3% occurs once or twice, and one nonsensical token can derail everything after it.

**With the newest Claude models, you can't set these values any more**: sending them is an error. They're controlled through the effort and the prompt ([Calling LLM APIs](../../06_llm_engineering/topic_01_llm_foundations/02_calling_llm_apis.md)). With open models, you do set them. Take the values from the model page, and not from memory: they were chosen together with the training.

```mermaid
flowchart LR
    A["logits<br/>one number per token"] --> B["divide by the<br/>temperature"] --> C["cut off:<br/>top k, top p, min p"] --> D["softmax:<br/>probabilities"] --> E["throw the dice"] --> F["one token"]
    F -->|"attach it,<br/>next round"| A
```

**How to read this diagram**

The model has done its calculations, and now one token has to be chosen from it. Read it from left to right.

1. **Logits:** one number for every token in the vocabulary, so perhaps 100,000 numbers. A high one means "fits well".
2. **Divide by the temperature:** a low one makes the differences larger, and a high one makes them smaller.
3. **Cut off:** the unlikely ones are removed. Top k keeps the k best, and top p keeps as many as are needed for, for example, 90 percent.
4. **Softmax** turns the rest into probabilities that add up to 1.
5. **Throw the dice:** one is chosen, and the likely ones win more often.
6. **It's attached to the text,** and the next round begins.

If the temperature is 0, there are no dice. The best one is always taken.

## 5. Generating: prefill and decode

```mermaid
flowchart LR
    P["Prompt<br/>2,000 tokens"] -->|"all at once"| F["Prefill:<br/>fill the KV cache"]
    F --> T1["token 1"]
    T1 -->|"only this one"| D["Decode"]
    D --> T2["token 2"]
    T2 --> D
```

**How to read this diagram**

There are two phases. They feel completely different, although it's the same model.

1. **Prefill:** the prompt with 2,000 tokens is processed all at once. The intermediate results are put into the KV cache.
2. **Token 1** comes out.
3. **Decode:** now only this **one** new token goes in. Everything before it is in the cache and doesn't need to be calculated again.
4. **Token 2,** then token 3, always one after the other.

Without the cache, the model would have to read all 2,000 tokens again for every single new one.

This explains why a long prompt mainly makes the beginning slower, and a long answer makes the rest longer. And it explains why the cache takes up memory: it grows with every token and for each user at the same time.

- **Prefill**: the entire prompt is processed in parallel. It decides on the time to the first token (**TTFT**).
- **Decode**: one token after the other. It decides on the tokens per second.

Without a cache, each step would have to calculate everything from the beginning. Let's measure that with a small randomly initialised model:

```python
import time
import torch
from transformers import LlamaConfig, LlamaForCausalLM

torch.manual_seed(0)
torch.set_num_threads(2)
config = LlamaConfig(vocab_size=1000, hidden_size=256, intermediate_size=512, num_hidden_layers=4, num_attention_heads=8, num_key_value_heads=2, max_position_embeddings=2048)
model = LlamaForCausalLM(config).eval()

@torch.inference_mode()
def generate(prompt, n, use_cache):
    ids, cache, times = prompt, None, []
    for _ in range(n):
        start = time.perf_counter()
        out = model(ids if cache is None else ids[:, -1:], cache=cache, use_cache=use_cache)
        cache = out.cache if use_cache else None
        ids = torch.cat([ids, out.logits[:, -1:].argmax(-1)], dim=1)
        times.append(time.perf_counter() - start)
    return ids, times

prompt = torch.randint(0, 1000, (1, 600))
generate(prompt, 2, True)                                             # warm up
a, with_cache = generate(prompt, 20, True)
b, without = generate(prompt, 20, False)
print("same result:", torch.equal(a, b))
print("decode is quicker with the cache:", sum(without[1:]) / sum(with_cache[1:]) > 5)
print("first step takes longer than the following ones:", with_cache[0] > 5 * sorted(with_cache[1:])[9])
```

```text
same result: True
decode is quicker with the cache: True
first step takes longer than the following ones: True
```

The same text, and with the cache, each further token takes only a fraction of the time. The price is memory ([9](09_attention_and_transformers.md#8-what-the-length-costs)).

**Speculative decoding:** a small model suggests five tokens, and the large one checks them all in one step (that's as quick as one). If four are right, you've got four for the price of one. The result is the same as from the large model alone.

## 6. When does it stop?

- The model produces the **end token** (EOS). It's learned that in training.
- `max_tokens` is reached. The text is cut off, and `stop_reason` says so. Check it.
- A **stop sequence** occurs.

If an open model talks endlessly, usually the end token or the template is wrong.

## 7. Enforcing structure

If the sampling can set tokens to 0, it can also set all those to 0 that don't fit a format. After `{"age": `, only digits are allowed. This is called **constrained decoding**:

```python
import re

vocabulary = ["4", "2", "forty", '"', "}", " years"]
scores = np.array([1.0, 0.5, 3.0, 2.0, 0.2, 1.5])                    # the model would prefer "forty"

def constrained(pattern_so_far, allowed):
    output = pattern_so_far
    while not output.endswith("}"):
        ok = np.array([allowed(output + t) for t in vocabulary])
        z = np.where(ok, scores, -np.inf)
        output += vocabulary[int(z.argmax())]
        scores[vocabulary.index("4")] -= 2                             # only for the example: don't repeat 4 for ever
    return output

print(constrained('{"age": ', lambda s: re.fullmatch(r'\{"age": \d{0,2}\}?', s) is not None and not s.endswith(": }")))
```

```text
{"age": 42}
```

That's how structured output works in APIs ([Structured output](../../06_llm_engineering/topic_02_prompts_and_context/06_structured_output.md)) and in vLLM. It guarantees the **form**, but not that 42 is right.

## How an AI Engineer uses this

You introduce an assistant for customers in five Indian languages. Three observations from the first week:

**The bill** is 2.1 times as high as planned. You had measured with English texts. With the token counter, you see: Tamil needs 2.6 times as many tokens for the same content with this model. You test another one whose tokenizer knows Indian languages better: 1.4 times. A change of model saves more than all the optimisation of the prompt.

**An open model** that you're testing as an alternative repeats itself endlessly. It was started with temperature 0 and without its chat template. With the template and the values from the model page, it's a different model.

**The time to the first word** is 4 seconds. Of that, 3.5 are prefill for 30,000 tokens of rules and examples, the same in every call. You put this block at the front and switch on prompt caching: 0.7 seconds.

All three problems looked like "the model is bad". None of them was.

## Common mistakes

- Estimating tokens with "words times 1.3" for other languages.
- Temperature 0 as protection against invented facts.
- High temperature **and** no cutting off.
- Leaving out the chat template.
- Not checking `stop_reason`.
- Having the model calculate, instead of giving it a tool.

## Interview questions with answers

**Question 1: What do temperature and top-p do?**

**Answer:** The model delivers a value per token, and softmax makes probabilities out of them. The temperature divides the values beforehand: below 1, the best ones become even more probable, above 1, the distribution becomes flatter. Top-p then only keeps the most probable tokens up to the sum p, and cuts off the improbable rest. For facts and formats, I choose a low temperature, for ideas a higher one with top-p. Neither changes what the model knows. With some new models, the provider no longer allows these settings at all.

**Why it matters:** Many say "creativity" without being able to explain what's calculated.

**Real example:** An open model occasionally wrote Chinese characters in English answers. Without top-p and at a temperature of 1.2, improbable tokens were drawn. With min-p 0.05, it was gone.

**Follow-up:** Is temperature 0 deterministic? **Answer:** Nearly. On GPUs, rounding and the grouping of requests can cause tiny differences, which now and then lead to a different token.

---

**Question 2: Why is the time to the first token different from the speed after it?**

**Answer:** At first, the whole prompt has to be processed. That's prefill, and it grows with the length of the prompt. After that, decode produces one token after the other, and thanks to the KV cache, only the newest token has to be calculated. So: a long prompt means a late start, a long answer means a long duration. Against the first, prompt caching and shorter contexts help, against the second, shorter answers, a smaller model or speculative decoding.

**Why it matters:** Whoever optimises latency has to know which of the two is the problem.

**Real example:** We'd shortened the answer, and nothing changed. 80% of the time was prefill.

**Follow-up:** What limits decode on a GPU? **Answer:** Mostly memory bandwidth: for each token, all active weights have to be read once.

### More questions, short answers

1. **What's BPE?** Merging the most frequent neighbouring pair again and again, until the vocabulary is full.
2. **Why are there no unknown words?** In an emergency, everything can be put together from single bytes.
3. **What's in a chat template?** The special tokens for roles and ends in the form that the model knows from its training.
4. **What does constrained decoding guarantee?** The form of the output, not its content.

## Quick revision

- Text to tokens (BPE), tokens to vectors, logits to a token.
- Other languages = more tokens. Measure.
- Temperature, then top-p or min-p.
- Prefill = TTFT, decode = tokens per second.
- KV cache: memory for time.

## Quick self-check

1. Temperature towards 0: which method does it become?
2. An answer of 800 tokens takes 20 seconds, of which 1 second to the first word. What do you optimise?
3. The same text has 900 tokens with model A and 1,300 with B. Mistake?

<details>
<summary>Answers</summary>

1. Greedy: always the most probable token.
2. Decode: a shorter answer, a quicker model.
3. No. Each model has its own tokenizer.

</details>

## Resources

- [Karpathy: let's build the GPT tokenizer](https://www.youtube.com/watch?v=zduSFxRajkE): everything about tokenizers
- [Tiktokenizer](https://tiktokenizer.vercel.app/): see how text is divided
- [Hugging Face: generation strategies](https://huggingface.co/docs/transformers/generation_strategies): all the methods with code

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Transformers.

**Previous:** [9: Attention and transformers](09_attention_and_transformers.md) · **Next:** [11: Hugging Face basics](11_hugging_face_basics.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2013_ml_and_deep_learning/topic_03_transformers/10_tokenizers_and_generation.md)*
