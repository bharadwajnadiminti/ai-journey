# 11: Hugging Face basics

**[Topic 3: Transformers](../README.md#topic-3-transformers)** · **Sub-topic 11 of 11** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [10: Tokenizers and generation](10_tokenizers_and_generation.md) · **Next:** [Fine-tuning, RAG or a better prompt (Fine-tuning and LLMOps)](../../14_fine_tuning_and_llmops/topic_01_fine_tuning/01_when_to_fine_tune.md)

---

## Overview

**Hugging Face** is two things: a platform with more than two million models and datasets (the **Hub**), and a family of Python libraries with which you use them. In this sub-topic, you find the right model, load it properly, write a classifier on embeddings, and learn what to pay attention to regarding licences and security.

**After this sub-topic you can**

- read a model page and judge whether a model is suitable
- load tokenizer and model and generate an answer
- use the chat template
- fix versions and load models safely
- decide between a pipeline, your own code and a server

**Why an AI Engineer needs it:** embeddings, rerankers, speech recognition, classifiers and open language models: you'll find nearly all of them here. And fine-tuning begins with `from_pretrained`.

## 1. The parts

```mermaid
flowchart LR
    H["Hub<br/>models, datasets, spaces"] --> T["transformers<br/>loading and using models"]
    H --> S["sentence-transformers<br/>embeddings, rerankers"]
    H --> D["datasets"]
    T --> P["peft: LoRA"]
    P --> R["trl: fine-tuning"]
    T --> A["accelerate:<br/>several GPUs"]
```

**How to read this diagram**

On the left is the Hub, the place where the models are. The arrows show which library builds on which.

1. **`transformers`** loads models and runs them. That's the most important one.
2. **`sentence-transformers`** is for embeddings and rerankers. You'll need it for RAG.
3. **`datasets`** loads and processes data.
4. **`peft`** builds on `transformers` and adds LoRA, so training with little memory.
5. **`trl`** builds on that and contains finished procedures for fine-tuning.
6. **`accelerate`** distributes the work among several graphics cards.

You don't have to learn all of them. For using a model, the first is enough. The path `transformers`, `peft`, `trl` only becomes interesting when you train something yourself.

A model on the Hub is a Git repository with these files:

| File | Contents |
|---|---|
| `config.json` | Architecture: layers, heads, sizes |
| `model.safetensors` | The weights |
| `tokenizer.json` | The tokenizer |
| `chat_template.jinja` | How a conversation becomes text |
| `generation_config.json` | Recommended temperature, end token |
| `README.md` | The **model card** |

## 2. Reading a model page

Before you load 20 GB, two minutes for this:

1. **Licence**: Apache 2.0 and MIT are free, also commercially. Others have conditions (number of users, purposes, naming). "Open" isn't a licence.
2. **Size**: parameters x 2 bytes = GB in 16 bit.
3. **Languages**: are yours tested, or only mentioned?
4. **Purpose**: base model or `-Instruct`/`-it`? A **base model** only continues text. For conversations, you need the instruct version.
5. **Origin**: the organisation itself, or a copy by somebody unknown?
6. **Context** and recommended settings.
7. **Rankings** with care: they're often measured on questions that the model knows.

`Qwen3.6-35B-A3B` read: family and version, 35 billion parameters, 3 billion active (MoE). `GGUF`, `AWQ`, `FP8` at the end say how it has been compressed ([Quantization](../../14_fine_tuning_and_llmops/topic_02_llmops/05_quantization.md)).

## 3. The quickest way: pipeline

```python
from transformers import pipeline

classify = pipeline("text-classification", model="cardiffnlp/twitter-roberta-base-sentiment-latest", revision="main")
print(classify(["The new version is great", "Third outage this week"]))

transcribe = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo", device_map="auto")
print(transcribe("meeting.mp3")["text"][:200])
```

One line for loading, one for using. Good for trying things out and for special tasks such as speech recognition. For your own application, you usually want more control.

## 4. Tokenizer and model

Downloading needs a connection to the Hub. So that you see what happens inside, we build a tiny model of our own. The calls are exactly the same as with a real one:

```python
import torch
from tokenizers import Tokenizer, models, pre_tokenizers, trainers, decoders
from transformers import AutoModelForCausalLM, AutoTokenizer, PreTrainedTokenizerFast, Qwen3Config, Qwen3ForCausalLM

raw = Tokenizer(models.BPE())
raw.pre_tokenizer, raw.decoder = pre_tokenizers.ByteLevel(add_prefix_space=False), decoders.ByteLevel()
raw.train_from_iterator(["how many days of leave do I get? you get thirty days of leave."] * 50,
                        trainers.BpeTrainer(vocab_size=320, special_tokens=["<pad>", "<|im_start|>", "<|im_end|>"], initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), show_progress=False))
tokenizer = PreTrainedTokenizerFast(tokenizer_object=raw, pad_token="<pad>", eos_token="<|im_end|>")
tokenizer.chat_template = ("{% for m in messages %}<|im_start|>{{ m.role }}\n{{ m.content }}<|im_end|>\n{% endfor %}"
                           "{% if add_generation_prompt %}<|im_start|>assistant\n{% endif %}")
torch.manual_seed(0)
model = Qwen3ForCausalLM(Qwen3Config(vocab_size=len(tokenizer), hidden_size=64, intermediate_size=128, num_hidden_layers=2, num_attention_heads=4, num_key_value_heads=2, head_dim=16,
                                     eos_token_id=tokenizer.eos_token_id, pad_token_id=tokenizer.pad_token_id))
model.save_pretrained("/tmp/tiny-model"); tokenizer.save_pretrained("/tmp/tiny-model")

# from here on, it's the same as with a real model from the Hub
name = "/tmp/tiny-model"                                    # for real: "Qwen/...", with revision="<commit>"
tokenizer = AutoTokenizer.from_pretrained(name)
model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32)
print(type(model).__name__, f"{model.num_parameters():,} parameters", tokenizer("how many days?")["input_ids"])
```

```text
Qwen3ForCausalLM 111,232 parameters [286, 288, 272, 33]
```

`Auto...` reads `config.json` and picks the right class. For large models, there's `device_map="auto"` (distributes across the available GPUs) and `dtype="auto"`.

```mermaid
flowchart LR
    T["messages"] -->|"chat template"| S["one long text"] -->|"tokenizer"| I["numbers"] -->|"generate"| N["more numbers"] -->|"decode"| A["answer as text"]
```

**How to read this diagram**

A model only works with numbers. Read from left to right how a question becomes an answer.

1. **The messages** are a list with roles, as you know it from the API.
2. **The chat template** makes one single long text out of it, with special marks between the roles. Each model has its own ones.
3. **The tokenizer** turns the text into numbers.
4. **`generate`** produces more numbers.
5. **`decode`** turns them back into text.

The second step is the one where most mistakes happen. If you use the marks of a different model, or none at all, there's no error message. The answers are simply strangely bad. So always use `apply_chat_template`, and never build the text yourself.

## 5. The chat template

A model has seen conversations in a very specific form in training. The template produces it:

```python
messages = [{"role": "user", "content": "how many days of leave?"}]
print(tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True))
```

```text
<|im_start|>user
how many days of leave?<|im_end|>
<|im_start|>assistant
```

`add_generation_prompt=True` adds the beginning of the answer, so that the model answers instead of continuing the question. Whoever simply gives `"how many days of leave?"` to an instruct model gets worse answers, without any error message.

To show that it works, we have our tiny model learn exactly one answer by heart. That's fine-tuning in its smallest form:

```python
answer = [{"role": "assistant", "content": "you get thirty days of leave."}]
ids = tokenizer.apply_chat_template(messages + answer, return_tensors="pt", return_dict=True)["input_ids"]
optimizer = torch.optim.AdamW(model.parameters(), lr=3e-3)
model.train()
for step in range(121):
    loss = model(input_ids=ids, labels=ids).loss           # the model shifts the labels by one itself
    if step in (0, 60, 120): print(step, round(loss.item(), 3))
    optimizer.zero_grad(); loss.backward(); optimizer.step()

model.eval()
inputs = tokenizer.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt", return_dict=True)
with torch.inference_mode():
    out = model.generate(**inputs, max_new_tokens=40, do_sample=False)
print(tokenizer.decode(out[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True))
```

```text
0 5.675
60 0.028
120 0.01
you get thirty days of leave.
```

Note the last line: `generate` returns the prompt **and** the answer. So you cut off the beginning.

For several texts at the same time (a batch), shorter ones have to be filled up. With language models, **on the left** (`tokenizer.padding_side = "left"`), so that the end of the prompt is directly in front of the answer. The `attention_mask` says what's only filling.

## 6. Embeddings and rerankers

For this, you take **sentence-transformers**:

```python
from sentence_transformers import CrossEncoder, SentenceTransformer

embedder = SentenceTransformer("BAAI/bge-m3", revision="<commit>")
vectors = embedder.encode(["30 days of leave", "How much holiday do I get?"], normalize_embeddings=True)
print(vectors[0] @ vectors[1])

reranker = CrossEncoder("BAAI/bge-reranker-v2-m3", revision="<commit>")
print(reranker.predict([("How much holiday?", "30 days of leave"), ("How much holiday?", "The canteen is closed")]))
```

Many embedding models need a **prefix**, such as `query: ` and `passage: `. It's on the model page, and is often overlooked. It costs several points of quality.

## 7. A classifier with your own data

The most useful recipe of this sub-topic: embeddings from a pre-trained model, and on top of them a small classifier. It needs a few hundred examples and no GPU. Here, a simple function plays the embedding model:

```python
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score

embed = lambda texts: HashingVectorizer(n_features=256, ngram_range=(1, 2)).transform(texts).toarray()      # for real: embedder.encode(texts)
rng = np.random.default_rng(0)
patterns = {"billing": ["invoice {} is wrong", "charged twice for {}", "refund for {} missing"], "login": ["cannot log in with {}", "password for {} rejected", "account {} locked"],
            "feature": ["please add {}", "can you support {}", "it would be nice to have {}"]}
things = ["order 17", "my team", "the app", "export", "api", "mobile", "march"]
texts, labels = zip(*[(rng.choice(p).format(rng.choice(things)), k) for k, p in patterns.items() for _ in range(60)])
print("accuracy:", cross_val_score(LogisticRegression(), embed(texts), labels, cv=5).mean().round(2))
```

```text
accuracy: 1.0
```

(100% only because the invented sentences are so simple. With real tickets, 80 to 95% is usual.)

The stages, by effort:

1. **LLM with a prompt**: no data necessary.
2. **Embeddings plus logistic regression**: from about 20 examples per class.
3. **SetFit**: also adjusts the embedding model. A little better with few examples.
4. **Fine-tuning a small encoder** (for example ModernBERT): from about 1,000 examples, with a GPU. The most accurate and quickest solution for many millions of calls.

Always begin at the top, and only go down when the numbers demand it.

```mermaid
flowchart LR
    T["your texts"] --> E["embedding model<br/>trained already, unchanged"] --> V["vectors"] --> C["small classifier<br/>learns in seconds"] --> L["label"]
```

**How to read this diagram**

You want to sort texts into categories and have only a few hundred examples. Read it from left to right.

1. **Your texts,** for example support tickets.
2. **A finished embedding model** turns each of them into a vector. It isn't changed. It already understands language.
3. **The vectors** now contain the meaning as numbers.
4. **A small classifier,** for example a logistic regression, only learns which area of these numbers belongs to which category. This takes seconds on a normal laptop.
5. **The label** comes out.

The difficult part, understanding language, has been done by somebody else with millions of texts. You only train the last, small step. This is called transfer learning, and it's often surprisingly close to the large solutions. So use it as your first comparison.

## 8. Security

- **`trust_remote_code=True`** executes Python code from the repository on your computer. Only for organisations that you trust, with a fixed commit, and in a container.
- **Only safetensors.** `.bin`, `.pt` and `.pkl` can contain code.
- **`revision="<commit>"`** in production. `main` can change overnight.
- **Similar names**: `Llama-3-offical` instead of the real one. Check the organisation.
- **Tokens**: with read rights only, in `HF_TOKEN`, not in the code ([Managing secrets](../../10_auth_and_ai_security/topic_03_api_and_ai_security/10_secrets_management.md)).
- **Datasets** have licences too, and may contain personal data or poisoned examples.

In a company, one copies approved models into one's own storage. Then no container depends on the Hub when starting, and nobody can change anything afterwards.

```shell
hf download Qwen/Qwen3.8-27B --revision COMMIT --local-dir ./models/qwen
```

Instead of `COMMIT`, write the ID of the version that you've checked. After that, set the environment variable `HF_HUB_OFFLINE` to `1`. From then on, nothing is loaded from the Hub any more:

**Windows (PowerShell):**

```powershell
$env:HF_HUB_OFFLINE = "1"
```

**Mac and Linux:**

```bash
export HF_HUB_OFFLINE=1
```

## 9. Which way for operation?

| Way | For |
|---|---|
| `transformers` in your program | Trying out, fine-tuning, small encoders |
| `sentence-transformers`, ONNX | Embeddings and rerankers in your own service |
| **vLLM, SGLang** | Open LLMs for many users ([Serving models with vLLM](../../14_fine_tuning_and_llmops/topic_02_llmops/06_serving_with_vllm.md)) |
| Ollama, llama.cpp | On your own computer |
| Inference providers, Bedrock | Open models without your own GPU |

`model.generate` handles one request after the other. For ten users at the same time, that's not enough. So never put it behind an API as an LLM server.

## How an AI Engineer uses this

You're looking for an embedding model for German and Hindi contracts. The ranking on the Hub shows 200. You filter: licence Apache or MIT, both languages, under 1 GB, at least 2,000 tokens of input. Six remain. Three have been published by organisations that you know.

You load the three, each with a fixed commit, and measure with **your** 80 questions. The winner of the public ranking comes last in Hindi. The second one is the best, but only after you add the prefix `query: ` from the model page: Hit@5 rises from 0.79 to 0.88.

You copy the files into your own bucket, note the commit, licence and result in the repository, and set `HF_HUB_OFFLINE=1`. Three weeks later, the Hub is unreachable for two hours. In your team, nobody notices.

## Common mistakes

- Using a base model for conversations.
- Without a chat template, or with the one of another model.
- Forgetting the prefix with embeddings.
- `revision="main"` in production.
- Not reading the licence, or only after the launch.
- `transformers` as an LLM server for many users.
- `trust_remote_code=True` because a guide says so.

## Interview questions with answers

**Question 1: How do you choose an open model for a task?**

**Answer:** First, the hard conditions: licence, languages, size for the hardware available, context length. This leaves a handful. Then I test with my own examples, with the right chat template and the recommended settings, and compare quality, latency and costs, also against an API model. Public rankings only serve for the preselection. For the winner, I fix the commit and copy it into our own storage.

**Why it matters:** The order shows practice: conditions, own test, fixing.

**Real example:** The first in the ranking was last with our Hindi questions. Without our own test, we'd have taken it.

**Follow-up:** Base or instruct? **Answer:** Instruct for conversations and tasks. Base only as a starting point for one's own training, or for real text continuation.

---

**Question 2: You have 500 labelled tickets and need a classifier. What do you do?**

**Answer:** I compare two simple ways: an LLM with a good prompt, and embeddings with logistic regression, evaluated with cross-validation. With 500 examples, the second is often equally good, and it costs practically nothing in operation. Only if that isn't enough and there are more data do I fine-tune a small encoder. For uncertain cases, I hand over to the LLM or a person.

**Why it matters:** You choose the cheapest solution that's enough, and can justify it.

**Real example:** Embeddings with logistic regression: 91%, 1 ms. LLM: 92%, 900 ms. We took the first, and the second for the uncertain 10%.

**Follow-up:** What does fine-tuning an encoder bring? **Answer:** Usually a few points, if there are enough examples, and a single small model instead of an embedding model plus a classifier.

### More questions, short answers

1. **What's a model card?** The description: purpose, data, licence, limits.
2. **Why safetensors?** Only numbers, no code, and quick to load.
3. **What does `add_generation_prompt` do?** Adds the beginning of the assistant's answer.
4. **Padding on the left or right when generating?** Left.

## Quick revision

- Licence, size, languages, instruct, origin.
- `AutoTokenizer`, `AutoModel...`, `apply_chat_template`, `generate`.
- Embeddings plus logistic regression first.
- Fix the commit, safetensors, no foreign code.
- vLLM for many users.

## Quick self-check

1. An instruct model continues your question instead of answering. What's missing?
2. Why do you cut the beginning off the output of `generate`?
3. A model has the licence "research only". May your customer chat use it?

<details>
<summary>Answers</summary>

1. The chat template with `add_generation_prompt=True`.
2. It contains the prompt as well.
3. No, not for a commercial product.

</details>

## Resources

- [Hugging Face LLM course](https://huggingface.co/learn/llm-course/chapter1/1): free, from the basics to fine-tuning
- [Transformers documentation](https://huggingface.co/docs/transformers/index): all classes
- [Sentence Transformers](https://sbert.net/): embeddings and rerankers with examples

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Transformers.

**Previous:** [10: Tokenizers and generation](10_tokenizers_and_generation.md) · **Next:** [Fine-tuning, RAG or a better prompt (Fine-tuning and LLMOps)](../../14_fine_tuning_and_llmops/topic_01_fine_tuning/01_when_to_fine_tune.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2013_ml_and_deep_learning/topic_03_transformers/11_hugging_face_basics.md)*
