# 11: Open models

**[Topic 3: Building LLM applications](../README.md#topic-3-building-llm-applications)** · **Sub-topic 11 of 13** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [10: Images, PDFs and audio](10_multimodal_input.md) · **Next:** [12: A first LLM application with simple evals](12_first_llm_app_and_evals.md)

---

## Overview

Besides the models that you only reach through an API, there are models whose weights you can download and run yourself: on your laptop, on a company server, or with a cloud provider. This sub-topic explains what "open" means, how much memory a model needs, how you try one out in ten minutes, and when it makes sense in a company.

**After this sub-topic you can**

- distinguish between open weights and open source, and read a licence for what matters
- calculate how much memory a model needs
- run a model on your own computer and call it from Python
- compare a hosted model with your own operation, including the costs
- give a reasoned recommendation

**Why an AI Engineer needs it:** "Can we run this ourselves? Our data mustn't leave the building." You'll hear this sentence in nearly every larger company. It's also the only way to practise without an API key and without costs.

## 1. What does "open" mean?

| Kind | What you get | Examples (December 2026) |
|---|---|---|
| Closed | Only an API | Claude, GPT, Gemini |
| **Open weights** | The finished weights to download | Qwen, Gemma, DeepSeek, GLM, gpt-oss, Kimi, Mistral |
| Open source in the strict sense | Weights, training code and data | OLMo |

Most "open source models" are open **weights**. You can run and fine-tune them, but you don't know what they were trained on.

**Read the licence** before you use one in a product:

- **Apache 2.0** and **MIT**: do nearly anything with it, including commercially. Smaller Qwen models, Gemma 4 and gpt-oss use Apache 2.0, and several DeepSeek models use MIT.
- **Licences of their own**: conditions, for example a limit for the number of users or turnover, a duty to name the model, or no commercial use at all. Some of the largest models of 2026 are like this.

The licence can differ from version to version within the same family. So look at the page of exactly the model you want to use.

## 2. How much memory does it need?

This is the most important calculation. A model consists of parameters, and each one takes up space:

```python
def memory_gb(parameters_in_billions: float, bits: int, overhead: float = 1.2) -> float:
    return round(parameters_in_billions * bits / 8 * overhead, 1)

for name, size in (("4 billion", 4), ("12 billion", 12), ("27 billion", 27), ("120 billion", 120)):
    print(f"{name:12} 16 bit: {memory_gb(size, 16):>6} GB    4 bit: {memory_gb(size, 4):>5} GB")
```

```text
4 billion    16 bit:    9.6 GB    4 bit:   2.4 GB
12 billion   16 bit:   28.8 GB    4 bit:   7.2 GB
27 billion   16 bit:   64.8 GB    4 bit:  16.2 GB
120 billion  16 bit:  288.0 GB    4 bit:  72.0 GB
```

The factor 1.2 is a reserve for the running operation. Long contexts and many users at the same time need considerably more, because the intermediate results for each conversation have to stay in memory (the **KV cache**, [Serving models with vLLM](../../14_fine_tuning_and_llmops/topic_02_llmops/06_serving_with_vllm.md)).

**Quantisation** means storing each number with fewer bits: 4 instead of 16. The model gets four times smaller and only a little worse. For trying things out on a laptop, 4 bits are the usual choice. More about this in [Quantization](../../14_fine_tuning_and_llmops/topic_02_llmops/05_quantization.md).

What fits where:

| Computer | Suitable size (4 bit) |
|---|---|
| Laptop with 8 GB | up to about 4 billion |
| Laptop with 16 GB | 8 to 12 billion |
| Mac with 32 GB, or a graphics card with 24 GB | 27 to 35 billion |
| Server with several GPUs | 100 billion and more |

**Mixture of experts (MoE).** Names like `35B-A3B` mean: 35 billion parameters in total, but only 3 billion are active for each token. The model needs the memory of the large number, but calculates at the speed of the small one. This makes such models pleasant on a computer with a lot of slow memory.

## 3. On your own computer in ten minutes

The simplest way is **Ollama**. After the installation:

```shell
ollama pull gemma4:12b
ollama run gemma4:12b "Explain notice periods in one sentence."
ollama list
```

The first line downloads the model, which is about 8 GB. Choose a smaller one if your computer has little memory. The second line asks it a question, and the third one shows which models you already have.

Look in the library on the website for the current names and sizes.

Ollama also starts a server that understands the format of OpenAI. So you can use the same library as in [2: Calling LLM APIs](../topic_01_llm_foundations/02_calling_llm_apis.md):

```python
from openai import OpenAI

local = OpenAI(base_url="http://localhost:11434/v1", api_key="not-needed")
response = local.chat.completions.create(
    model="gemma4:12b",
    messages=[{"role": "system", "content": "Answer in at most two sentences."},
              {"role": "user", "content": "What is a notice period?"}],
)
print(response.choices[0].message.content)
```

Here, it's the older interface `chat.completions`, because nearly all open servers support it. With this, you can work through most of the exercises in this section for free.

| Tool | For what |
|---|---|
| **Ollama** | The simplest start on your own computer |
| **LM Studio** | The same with a graphical user interface |
| **llama.cpp** | The engine behind many tools, also without a graphics card |
| **vLLM**, **SGLang** | Servers for many users, with GPUs |
| **Hugging Face transformers** | From Python, for experiments and fine-tuning |

You find models on **Hugging Face**. Look at the model card: licence, languages, context length, and the variant. `Instruct` or `it` in the name means "follows instructions". Without it, it's usually a base model that only continues text ([1: How LLMs work](../topic_01_llm_foundations/01_how_llms_work.md)).

## 4. How good are they?

The best open models of December 2026 are close behind the best closed ones in many tests, but they have hundreds of billions of parameters and need a whole server full of GPUs. What runs on your laptop is a class or two weaker. For many tasks, that's enough: classifying, extracting, rewriting, answering from given passages.

Typical weaknesses of small models: long instructions with many rules, tool calls over many steps, languages other than English, and less reliable formats. The last can be repaired, because servers such as vLLM and Ollama can force a JSON schema ([6: Structured output](../topic_02_prompts_and_context/06_structured_output.md)).

As always: don't trust the ranking. Test with 50 cases of your own.

## 5. Run it yourself, or use an API?

Let's do the sums with a server that has a GPU for 2.50 dollars an hour:

```python
def self_hosted_per_month(gpu_per_hour: float, servers: int = 1) -> float:
    return gpu_per_hour * 24 * 30 * servers

def api_per_month(questions: int, tokens_in: int, tokens_out: int, price_in: float, price_out: float) -> float:
    return questions * (tokens_in * price_in + tokens_out * price_out) / 1_000_000

own = self_hosted_per_month(2.50, servers=2)                # two, so that one may fail
for questions in (10_000, 100_000, 1_000_000):
    small = api_per_month(questions, 3_000, 300, 0.10, 0.50)
    medium = api_per_month(questions, 3_000, 300, 2.00, 10.00)
    print(f"{questions:>9,} questions: own {own:,.0f} | small API model {small:,.0f} | medium {medium:,.0f}")
```

```text
   10,000 questions: own 3,600 | small API model 4 | medium 90
  100,000 questions: own 3,600 | small API model 45 | medium 900
1,000,000 questions: own 3,600 | small API model 450 | medium 9,000
```

The GPU costs the same, whether it's working or not. So your own operation only pays off with a **high and steady load**, compared with a model of the same class. And the working time of the people who run it isn't even in there. "We'll run it ourselves to save money" is wrong in most cases.

There are good reasons, though:

- **Data mustn't leave the building**, for legal reasons or because of a contract.
- **No internet**: factories, ships, devices.
- **Control**: nobody switches the model off or changes it.
- **Fine-tuning** exactly as you want it.
- **Very large, steady quantities.**
- **Short distances** for low latency.

And there's a way in between: many cloud providers **host** open models for you and charge by token, for example Amazon Bedrock, Google, Together or Fireworks. You save the operation, and can still change provider, because others offer the same model. For the question of data protection, the contract and the region often matter more than who owns the GPU. Major providers offer contracts under which data isn't stored or used for training.

```mermaid
flowchart TD
    A{"May the data go to a<br/>cloud provider with a contract?"} -->|"no"| B["Run an open model yourself"]
    A -->|"yes"| C{"Do you need a special model,<br/>or independence?"}
    C -->|"no"| D["Closed model through an API"]
    C -->|"yes"| E["Open model, hosted by<br/>a provider"]
    E -->|"high, steady load"| B
```

**How to read this diagram**

You're deciding whether to run a model yourself. Begin at the top.

1. **May the data go to a cloud provider, with a contract?** If not, for example with certain patient data, only running it yourself is left.
2. **If yes: do you need a special model or independence?** If not, take a closed model through an API. That's the right answer for most projects, because you can start today.
3. **If yes,** take an open model, but let a provider run it. You pay per token and don't have to look after any graphics cards.
4. **The arrow from there to "yourself"** only applies if there's a high and steady load. A graphics card costs the same whether it's working or not. If it has nothing to do at night, the API is usually cheaper.

Cost alone is rarely a good reason at the beginning. People tend to forget the working time.

## 6. What belongs to running it yourself

Starting the model is the smallest part. You also have to look after: updates, failures, scaling with varying load, monitoring, security of the server, and comparing new models. Plan at least one person who does this, and a second one for holidays.

## How an AI Engineer uses this

A hospital wants to have doctors' letters summarised. The data mustn't leave the building. You proceed like this:

1. **Clarify the requirement.** Does "must not leave" mean the building, or the country, or "no use for training"? Here, it really means the building.
2. **Build with a strong API model and invented letters.** This shows whether the idea works, without data protection problems.
3. **Test set** with 80 anonymised letters, rated by two doctors.
4. **Compare three open models** in sizes that fit on the hardware that can be bought. The one with 27 billion parameters reaches 88 percent, the API model 93.
5. **Work on the prompt** for the open model: shorter instructions, one more example, a fixed format. 91 percent.
6. **Operation** with vLLM on two servers, and a time limit for requests at the same time.

The decision was made with numbers: 2 points worse, but permitted. The doctors read every letter anyway before signing it.

## Common mistakes

- Not reading the licence.
- Expecting the quality of the largest models from a small one.
- Taking a prompt from a large model without changing it.
- Choosing a base model instead of an instruct model.
- Leaving a GPU server running over the weekend. That's 120 dollars for nothing.
- Downloading models from unknown sources. Use the pages of the makers, and files in the format `safetensors`, because older formats can execute code when they're loaded.

## Interview questions with answers

**Question 1: When would you use an open model instead of an API?**

**Answer:** If the data really mustn't leave the building, if it has to work without internet, if I need to fine-tune deeply, or if the load is so high and steady that a GPU of my own is well used. Otherwise, I begin with an API, because I get the best quality without operating anything. In between are hosted open models. In each case, I decide with my own test set and a full calculation that includes the work.

**Why it matters:** The question tests whether you decide by requirements and not by enthusiasm.

**Real example:** A team ran its own model for 3,600 dollars a month to answer 20,000 questions. The same quality through an API would have cost less than 200 dollars.

**Follow-up:** How do you estimate the hardware? **Answer:** Parameters times bytes per parameter plus a reserve for the context and simultaneous users. Then a load test with real lengths, because the KV cache often becomes the limit.

---

**Question 2: What does quantisation do?**

**Answer:** The weights are stored with fewer bits, for example 4 instead of 16. The model needs about a quarter of the memory and is often faster, because less has to be moved. The quality falls slightly, more so with small models and below 4 bits. I test it with my own cases.

**Why it matters:** Without it, hardly any useful model would fit on normal hardware.

**Real example:** A model with 27 billion parameters needs about 65 GB in 16 bits and about 16 in 4. So it fits on a single graphics card.

**Follow-up:** Where do you notice the loss first? **Answer:** With rare languages, long calculations and exact formats, and hardly with simple classification.

### More questions, short answers

1. **Open weights or open source?** With open weights, the training data and code are missing.
2. **What does `35B-A3B` mean?** 35 billion parameters, 3 billion of them active per token (mixture of experts).
3. **What does `Instruct` mean?** The model was trained to follow instructions.
4. **Why `safetensors`?** The format contains only numbers and can't execute any code.

## Quick revision

```text
memory (GB) = billions of parameters * bits / 8 * 1.2
```

- Read the licence of exactly this version.
- Ollama for the laptop, vLLM for a server, both with an interface like OpenAI's.
- Own operation pays off with steady, high load or strict requirements.
- Hosted open models are the way in between.
- Test with your own cases, and adapt the prompt.

## Quick self-check

1. Does a model with 8 billion parameters in 4 bits fit in 8 GB?
2. Your GPU server is used for 5 percent of the time. Is it economical?
3. A model's licence says "non-commercial". May you use it in a pilot with a paying customer?

<details>
<summary>Answers</summary>

1. About 4.8 GB with the reserve, so yes, but the operating system and other programs need space too. It'll be tight with a long context.
2. No. You pay for 95 percent idle time. An API that charges by token would nearly always be cheaper.
3. No. That's commercial use. Look for another model, or ask for a licence.

</details>

## Resources

- [Ollama](https://ollama.com/): download and library
- [Hugging Face models](https://huggingface.co/models): model cards and licences
- [vLLM documentation](https://docs.vllm.ai/): the server for production

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Building LLM applications.

**Previous:** [10: Images, PDFs and audio](10_multimodal_input.md) · **Next:** [12: A first LLM application with simple evals](12_first_llm_app_and_evals.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2006_llm_engineering/topic_03_llm_applications/11_open_models.md)*
