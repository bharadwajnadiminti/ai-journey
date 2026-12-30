# 3: LoRA and QLoRA

**[Topic 1: Fine-tuning](../README.md#topic-1-fine-tuning)** · **Sub-topic 3 of 7** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [2: Preparing training data](02_training_data.md) · **Next:** [4: Preference tuning and distillation](04_alignment_and_distillation.md)

---

## Overview

Training all the weights of a model with 8 billion parameters needs over 100 GB of GPU memory. **LoRA** trains only a small addition of less than one percent, and achieves nearly the same with it. **QLoRA** also compresses the base model, so that it fits on one ordinary graphics card. In this sub-topic, you build LoRA yourself and then carry out a complete run with the usual libraries.

**After this sub-topic you can**

- explain and program LoRA
- choose the settings `r`, `alpha`, target layers and learning rate
- write a training run with TRL and PEFT
- judge the result, merge it and deliver it
- say when QLoRA and when full training

**Why an AI Engineer needs it:** LoRA is the standard for customising open models, both on your own GPU and at the cloud providers, whose "fine-tuning" is mostly LoRA inside.

## 1. The idea

A layer is a large matrix `W`, for example 4096 x 4096 = 16.8 million numbers. LoRA freezes `W` and adds the product of two narrow matrices:

```text
output = x @ W  +  x @ A @ B * (alpha / r)

W: 4096 x 4096   frozen          16,777,216
A: 4096 x r      trained         r = 16:  65,536
B: r x 4096      trained         r = 16:  65,536
```

```mermaid
flowchart LR
    X["x"] --> W["W<br/>frozen"]
    X --> A["A<br/>4096 to 16"] --> B["B<br/>16 to 4096"]
    W --> P["+"]
    B -->|"x alpha / r"| P
    P --> Y["output"]
```

**How to read this diagram**

An input `x` goes along two ways at the same time. At the plus, they come together again.

1. **Upper way, `W`:** the original weights of the model. They're frozen, so nothing about them changes.
2. **Lower way, `A` and `B`:** two small matrices. A squeezes the 4,096 numbers down to 16, and B makes 4,096 out of them again. Only these two are trained.
3. **The factor alpha / r** determines how strongly the addition counts.
4. **At the plus,** both are added up: the old knowledge and the small correction.

Look at the numbers above: 131,000 trainable values instead of 16.7 million, so less than one percent.

Why does this work? The **change** that's necessary for a new task is simple in comparison with everything that the model can do. A few directions are enough. That's meant by **low rank**.

`B` starts with zeros. So at the beginning, the addition is exactly 0, and the model behaves as before.

## 2. Built yourself

```python
import torch
from torch import nn

class LoRA(nn.Module):
    def __init__(self, base: nn.Linear, r=8, alpha=16):
        super().__init__()
        self.base = base.requires_grad_(False)                       # frozen
        self.A = nn.Parameter(torch.randn(base.in_features, r) / r ** 0.5)
        self.B = nn.Parameter(torch.zeros(r, base.out_features))     # begins with zero
        self.scale = alpha / r

    def forward(self, x):
        return self.base(x) + x @ self.A @ self.B * self.scale

    def merged(self) -> nn.Linear:
        new = nn.Linear(self.base.in_features, self.base.out_features, bias=self.base.bias is not None)
        new.weight.data = self.base.weight + (self.A @ self.B).T * self.scale
        if self.base.bias is not None: new.bias.data = self.base.bias.clone()
        return new

torch.manual_seed(0)
x = torch.randn(4, 1024)
layer = nn.Linear(1024, 1024)
lora = LoRA(layer)
trainable = sum(p.numel() for p in lora.parameters() if p.requires_grad)
print("unchanged at the start:", torch.equal(lora(x), layer(x)), "| trainable:", trainable, f"= {trainable / sum(p.numel() for p in lora.parameters()):.1%}")
lora.B.data = torch.randn_like(lora.B) * 0.1
print("merged gives the same:", torch.allclose(lora(x), lora.merged()(x), atol=1e-4))
```

```text
unchanged at the start: True | trainable: 16384 = 1.5%
merged gives the same: True
```

`merged` calculates the addition firmly into the weights. After that, it's an ordinary model again, without any additional computing time.

## 3. Does it learn?

A small experiment: a network learns task 1 with all its weights. Then task 2 comes, which resembles it. We compare LoRA with full training:

```python
def task(shift, n=4000, seed=0):
    g = torch.Generator().manual_seed(seed)
    X = torch.randn(n, 20, generator=g)
    return X, ((X[:, 0] * X[:, 1] + shift * X[:, 2] + X[:, 3]) > 0).long()

def fit(net, data, steps=600, lr=3e-3):
    opt = torch.optim.AdamW([p for p in net.parameters() if p.requires_grad], lr=lr)
    X, y = data
    for _ in range(steps):
        i = torch.randint(0, len(X), (128,))
        loss = nn.functional.cross_entropy(net(X[i]), y[i])
        opt.zero_grad(); loss.backward(); opt.step()
    return net

@torch.inference_mode()
def accuracy(net, data): return round((net(data[0]).argmax(1) == data[1]).float().mean().item(), 3)

import copy
torch.manual_seed(0); torch.set_num_threads(2)
old, new, new_test = task(0.0), task(2.0), task(2.0, seed=9)
base = fit(nn.Sequential(nn.Linear(20, 256), nn.ReLU(), nn.Linear(256, 256), nn.ReLU(), nn.Linear(256, 2)), old)
print("base model on the new task:", accuracy(base, new_test))
for r in (1, 4, 16):
    net = copy.deepcopy(base)
    for i in (0, 2, 4): net[i] = LoRA(net[i], r=r, alpha=2 * r)
    n = sum(p.numel() for p in net.parameters() if p.requires_grad)
    print(f"LoRA r={r:2}: {accuracy(fit(net, new), new_test)}  with {n:6,} trainable numbers")
full = fit(copy.deepcopy(base), new)
print(f"everything  : {accuracy(full, new_test)}  with {sum(p.numel() for p in full.parameters()):6,}")
```

```text
base model on the new task: 0.676
LoRA r= 1: 0.846  with  1,046 trainable numbers
LoRA r= 4: 0.96  with  4,184 trainable numbers
LoRA r=16: 0.958  with 16,736 trainable numbers
everything  : 0.958  with 71,682
```

`r=1` isn't enough: one single direction can't describe the new task. But with `r=4`, 6% of the numbers already reach the same as training everything, and `r=16` brings nothing more. With large models, the ratio is even much more favourable.

## 4. The settings

| Setting | Meaning | Beginning |
|---|---|---|
| `r` | Width of the narrow matrices | 16. More for difficult tasks and much data (32 to 128) |
| `lora_alpha` | Strength of the addition (`alpha / r`) | the same as `r`, or double |
| `target_modules` | Which layers | `"all-linear"`: attention **and** MLP. Better than only attention |
| `lora_dropout` | Against overfitting | 0 to 0.05 |
| Learning rate | | `1e-4` to `2e-4`, higher than with full training |
| Epochs | | 1 to 3. Watch the validation loss |
| Batch | | As large as possible, with accumulation |

`alpha` and learning rate have a similar effect. So leave `alpha` alone and tune the rate.

## 5. QLoRA

The base model is only read, not trained. So it can be loaded with 4 bits per weight ([5: Quantization](../topic_02_llmops/05_quantization.md)), and only the small addition calculates in 16 bits:

```python
def memory_gb(billions, bits, trainable_share=0.006, activations=4):
    return round(billions * bits / 8 + billions * trainable_share * 16 + activations, 1)    # 4 weight, 4 gradient, 8 Adam bytes

for size in (4, 8, 27, 70):
    print(f"{size:3} billion   LoRA {memory_gb(size, 16):6} GB   QLoRA {memory_gb(size, 4):6} GB")
```

```text
  4 billion   LoRA   12.4 GB   QLoRA    6.4 GB
  8 billion   LoRA   20.8 GB   QLoRA    8.8 GB
 27 billion   LoRA   60.6 GB   QLoRA   20.1 GB
 70 billion   LoRA  150.7 GB   QLoRA   45.7 GB
```

(Rough values. The activations depend on the batch and length.) A model with 27 billion fits on a card with 24 GB with QLoRA. The price: a little slower, and sometimes slightly worse than LoRA.

- **Enough memory** for 16 bit: LoRA.
- **Tight**: QLoRA.
- **Very much data**, and the model is to learn something fundamentally new: train all the weights.

```text
                     base model                          addition          8B in total
LoRA                 16 bit  ################  frozen     16 bit, trained   ~ 21 GB
QLoRA                 4 bit  ####              frozen     16 bit, trained   ~ 9 GB
```

**How to read this diagram**

Both train the same small addition. The difference is how the large, frozen model is stored. The bars show its size.

1. **LoRA:** the base model is there with 16 bits per number. A model with 8 billion parameters needs about 21 GB in total for training.
2. **QLoRA:** the same base model is squeezed to 4 bits. It takes up only a quarter, and you need about 9 GB in total.

The addition itself is trained in 16 bits in both cases, because small changes need precise numbers.

So with QLoRA, a normal graphics card with 12 or 16 GB is enough. The price: it's slower, because the numbers have to be unpacked again for every calculation, and the result can be slightly worse. If you have enough memory, take LoRA.

## 6. A real run

This is what a complete training with TRL looks like. You need a GPU with 16 GB, for example in the free offers of Colab or Kaggle:

```python
# uv add trl peft bitsandbytes datasets
import torch
from datasets import load_dataset
from peft import LoraConfig
from transformers import AutoModelForCausalLM, BitsAndBytesConfig
from trl import SFTConfig, SFTTrainer

NAME, COMMIT = "Qwen/Qwen3-4B", "<commit>"                       # choose a current model, fix the commit
data = load_dataset("json", data_files={"train": "train.jsonl", "val": "val.jsonl"})     # with "messages"

model = AutoModelForCausalLM.from_pretrained(
    NAME, revision=COMMIT, dtype=torch.bfloat16, device_map="auto",
    quantization_config=BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16),   # leave out = LoRA
)
trainer = SFTTrainer(
    model=model,
    train_dataset=data["train"], eval_dataset=data["val"],
    peft_config=LoraConfig(r=16, lora_alpha=32, target_modules="all-linear", lora_dropout=0.05, task_type="CAUSAL_LM"),
    args=SFTConfig(
        output_dir="out", max_length=2048, assistant_only_loss=True,
        num_train_epochs=2, learning_rate=1e-4, warmup_steps=20, lr_scheduler_type="cosine",
        per_device_train_batch_size=4, gradient_accumulation_steps=4, gradient_checkpointing=True, bf16=True,
        eval_strategy="steps", eval_steps=50, save_steps=50, load_best_model_at_end=True, metric_for_best_model="eval_loss",
        logging_steps=10, seed=0, report_to="none",
    ),
)
trainer.train()
trainer.save_model("tickets-lora-v1")                            # only the addition: a few dozen MB
```

This script was tried out with these versions on a tiny model: `transformers` 5.27, `trl` 1.20, `peft` 0.22.

Before the full run:

1. **Look at one example exactly as the model sees it**: `print(trainer.processing_class.decode(trainer.train_dataset[0]["input_ids"]))`. Template right? End token there?
2. **`max_length`**: how many examples are cut off? If the answer is at the end, it's precisely this that's missing.
3. **50 steps**, then generate ten answers and read them.

The libraries change quickly. Fix the versions in the lock file, and look at the current documentation. **Unsloth** offers the same with less memory and time, **Axolotl** with a configuration file instead of code.

## 7. Has it become better?

The loss alone doesn't say. Compare on the same test cases:

```python
from math import comb

results = {"large model, prompt": 0.90, "small model, prompt": 0.81, "small model, LoRA": 0.93}
baseline, n = results["small model, prompt"], 300
for name, share in results.items():
    print(f"{name:21} {share:.0%}  +- {1.96 * (share * (1 - share) / n) ** 0.5:.1%}")

only_new, only_old = 48, 12                               # cases that only one of the two solved
p = 2 * sum(comb(60, k) for k in range(only_old + 1)) / 2 ** 60
print("small with LoRA against small with prompt, p =", f"{p:.6f}")
```

```text
large model, prompt   90%  +- 3.4%
small model, prompt   81%  +- 4.4%
small model, LoRA     93%  +- 2.9%
small with LoRA against small with prompt, p = 0.000003
```

Always check as well:

- **What has got worse?** General questions, other languages, refusals. If something else suffers, that's called **catastrophic forgetting**. LoRA alleviates it, but doesn't prevent it.
- **Security**: even harmless training data can weaken learned safety rules. Repeat your attack tests ([Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md#8-testing-attacks)).

## 8. Delivering

Two possibilities:

- **Merge**: `model.merge_and_unload()`, save, and deliver like an ordinary model. With QLoRA, load the base model in 16 bit for this first.
- **Leave it separate**: a server such as vLLM loads the base model once and several LoRA additions beside it ([6: Serving models with vLLM](../topic_02_llmops/06_serving_with_vllm.md)). Each request chooses its own. 20 customers with 20 adjustments need only one GPU instead of 20.

```shell
vllm serve Qwen/Qwen3-4B --enable-lora --lora-modules tickets=./tickets-lora-v1 legal=./legal-lora-v3
```

The addition only fits the **exact** base model with which it was trained. So save the name and commit with it.

## How an AI Engineer uses this

Your classifier for tickets now runs with a large model for 1,400 dollars a month. A small open model with the same prompt manages 81%.

- **Data:** 1,840 examples ([2: Preparing training data](02_training_data.md)).
- **Run 1:** QLoRA, `r=16`, 3 epochs, 35 minutes on a rented GPU, 0.70 dollars. 91%. The validation loss was lowest after 1.4 epochs.
- **Run 2:** stop at the best state, `all-linear` instead of only attention. 93%.
- **Run 3:** `r=64`. 93%, no gain. So it stays at 16.
- **Check:** in 100 general questions, one is worse. The attack tests are unchanged.

Together 2.10 dollars of GPU time, and two days of work, most of it for looking at mistakes. It runs beside two other LoRA additions on a GPU that was already there. The larger bill was the prepared data: nine days.

## Common mistakes

- Wrong or missing chat template.
- `max_length` cuts off the answers.
- Too many epochs.
- Only attention as the target, and wondering about a weak effect.
- Comparing only the loss, not the task.
- Using the addition with another base model.
- Not checking general abilities and security.

## Interview questions with answers

**Question 1: How does LoRA work?**

**Answer:** The original weights remain frozen. Beside each chosen layer, one puts two narrow matrices, A and B, whose product is added to the output. Only these are trained, typically under one percent of the weights. It works because the necessary change has a low rank. B begins with zeros, so the model starts unchanged. Afterwards, one can calculate the product into the weights, or load several additions at runtime. The advantages: much less memory, small files, less forgetting.

**Why it matters:** The most frequent question about fine-tuning. Draw the picture with W, A and B.

**Real example:** Our addition for a 4B model is 60 MB in size. We run three tasks with one base model on one GPU.

**Follow-up:** What does QLoRA do differently? **Answer:** The frozen base is loaded in 4 bit. The additions calculate in 16 bit. So a 27B model fits on a 24 GB card for training.

---

**Question 2: Your customised model has a good loss but gives bad answers. Where do you look?**

**Answer:** First at the examples after the template: does it look like in operation, is the end token there, is the answer cut off? Then whether the loss is calculated on the assistant's part only, otherwise the model learns to write questions. Then at the way of generating: same template, sensible sampling values, the right addition loaded. Then at the validation loss: with too many epochs, it learns by heart. And finally at the data: contradictions and monotony.

**Why it matters:** It's exactly what happens in practice, and the order saves days.

**Real example:** With us, the server applied a different system prompt from the training. With the same one, the rate rose from 74 to 93%.

**Follow-up:** How do you notice such a thing early? **Answer:** After 50 steps, I generate ten answers in the way that operation does it, and read them.

### More questions, short answers

1. **What does `r` mean?** The width of the narrow matrices, so the capacity of the addition.
2. **Why does B begin with zeros?** So that the model is unchanged at the start.
3. **What's catastrophic forgetting?** Through the new training, the model loses earlier abilities.
4. **Merge or leave it separate?** Merge for one task, separate for several on one base model.

## Quick revision

```text
W + A @ B * alpha / r      r = 16, all-linear, rate 1e-4, 1 to 3 epochs
```

- LoRA if there's enough memory, QLoRA if it's tight.
- One example after the template, 50 steps, ten answers, only then the long run.
- Compare with the task, not with the loss.
- Check general abilities and security.

## Quick self-check

1. A layer with 4096 x 4096, `r = 8`: how many trainable numbers?
2. The validation loss is lowest after 0.9 epochs. You've set 3. What do you do?
3. May you use a LoRA addition for `Qwen3-4B` with `Qwen3-8B`?

<details>
<summary>Answers</summary>

1. 2 x 4096 x 8 = 65,536.
2. Take the state at 0.9 (`load_best_model_at_end`), and then more or more varied data.
3. No. The sizes don't fit, and even with the same size, it would only suit its own base.

</details>

## Resources

- [LoRA: the paper](https://arxiv.org/abs/2106.09685): short and readable
- [PEFT documentation](https://huggingface.co/docs/peft/index): all the settings
- [TRL: SFTTrainer](https://huggingface.co/docs/trl/sft_trainer): the current version of the training script

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Fine-tuning.

**Previous:** [2: Preparing training data](02_training_data.md) · **Next:** [4: Preference tuning and distillation](04_alignment_and_distillation.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2014_fine_tuning_and_llmops/topic_01_fine_tuning/03_lora_and_qlora.md)*
