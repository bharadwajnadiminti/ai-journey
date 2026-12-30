# 2: Calling LLM APIs

**[Topic 1: How LLMs work and first calls](../README.md#topic-1-how-llms-work-and-first-calls)** · **Sub-topic 2 of 13** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [1: How LLMs work](01_how_llms_work.md) · **Next:** [3: Tokens, cost and latency](03_tokens_cost_latency.md)

---

## Overview

Now you call a model from your own code. All large providers work in a similar way: you send instructions and messages over HTTPS, and get back text and a count of the tokens. This sub-topic shows the calls for Claude, OpenAI and Gemini side by side, and how to write a small layer of your own around them, so that your application doesn't depend on one provider.

**After this sub-topic you can**

- call a model with the official libraries
- explain the roles system, user and assistant
- set the most important parameters, and read the end reason and the usage
- hold a conversation with several messages, and stream an answer
- hide the provider behind your own small client

**Why an AI Engineer needs it:** this call is in the middle of everything that follows: RAG, agents, evaluation. And models change every few months. If the name of a provider stands in 40 files, every change is a project.

Names of models and prices in these notes are from December 2026. They change quickly. Look at the provider's list before you decide on one.

## 1. A key, and where it belongs

You create an API key in the console of the provider. The key is like a credit card: whoever has it spends your money. So:

```text
ANTHROPIC_API_KEY=...
OPENAI_API_KEY=...
```

This is a file called `.env` in the folder of your project. Its name must be in `.gitignore`.

- Never in the code, never in Git, never in the browser or in an app on a phone.
- Set a monthly spending limit in the console **before** the first call.
- Use separate keys for development and production.

The libraries read these variables by themselves. More about this in [Managing secrets](../../10_auth_and_ai_security/topic_03_api_and_ai_security/10_secrets_management.md). You don't have a key yet? You can write and test most of the exercises with a fake client (section 7), and use an open model on your own computer ([11: Open models](../topic_03_llm_applications/11_open_models.md)).

## 2. The first call

```shell
uv add anthropic openai
```

```python
import anthropic

client = anthropic.Anthropic()          # reads ANTHROPIC_API_KEY

response = client.messages.create(
    model="claude-opus-5-6",
    max_tokens=1000,
    system="You answer questions about HR rules in at most two sentences.",
    messages=[{"role": "user", "content": "What is a notice period?"}],
)
text = "".join(block.text for block in response.content if block.type == "text")
print(text)
print(response.stop_reason, response.usage.input_tokens, response.usage.output_tokens)
```

Example of an output:

```text
A notice period is the time between handing in a resignation and the last working day. Its length is
set in the employment contract or by law.
end_turn 38 41
```

The content of the answer is a **list of blocks**, because an answer may contain other things besides text, such as thinking or the wish to call a tool. So always filter by type instead of taking `content[0].text`.

The same with OpenAI:

```python
from openai import OpenAI

openai_client = OpenAI()                # reads OPENAI_API_KEY

response = openai_client.responses.create(
    model="gpt-6.2-sol",
    max_output_tokens=1000,
    instructions="You answer questions about HR rules in at most two sentences.",
    input=[{"role": "user", "content": "What is a notice period?"}],
)
print(response.output_text)
print(response.status, response.usage.input_tokens, response.usage.output_tokens)
```

And with Google's Gemini:

```python
from google import genai
from google.genai import types

gemini = genai.Client()                 # reads GEMINI_API_KEY
response = gemini.models.generate_content(
    model="gemini-3.8-flash",
    contents="What is a notice period?",
    config=types.GenerateContentConfig(
        system_instruction="You answer questions about HR rules in at most two sentences.",
        max_output_tokens=1000,
    ),
)
print(response.text, response.usage_metadata.prompt_token_count)
```

| | Claude | OpenAI (Responses) | Gemini |
|---|---|---|---|
| Instructions | `system` | `instructions` | `system_instruction` |
| Messages | `messages` | `input` | `contents` |
| Longest answer | `max_tokens` (required) | `max_output_tokens` | `max_output_tokens` |
| Text | blocks in `content` | `output_text` | `text` |
| Why it ended | `stop_reason` | `status`, `incomplete_details` | `finish_reason` |
| Role of the model | `assistant` | `assistant` | `model` |

In many examples on the internet, you'll see `client.chat.completions.create(...)`. This is OpenAI's older interface. It still exists, and many other providers and open servers copy it, so that you can use them with the same library and another `base_url`.

In companies, the models are often called through a cloud, such as Amazon Bedrock ([Amazon Bedrock Architecture and Foundation Models](../../12_aws/topic_04_bedrock/15_bedrock_architecture.md)), because contract, rights and billing are already arranged there. The idea is the same.

## 3. Roles

```mermaid
flowchart TD
    S["system: rules of the application<br/>written by you"] --> U["user: what the person says"]
    U --> A["assistant: what the model answered"]
    A --> U2["user: next question"]
    U2 --> A2["assistant: ..."]
```

**How to read this diagram**

Read it from top to bottom. This is the list of messages that you send to the model.

1. **system:** the rules of your application. It stands there once, at the beginning.
2. **user:** what the person has written.
3. **assistant:** what the model answered to it. You add this yourself after every call.
4. **user:** the next question.
5. **assistant:** the model writes this next.

After `system`, the two roles take turns. The model always sees the complete list, and it writes the continuation.

You can also write an `assistant` message that the model never said. That's how examples are given: you put in a question and an ideal answer, and the model copies the style.

- **system**: who the assistant is, what it may do, how it answers. It has more weight than the user's messages. Users don't see it, but don't put secrets in it. With some persistence, people can get a model to repeat it.
- **user**: the input. Also documents and search results that your application adds.
- **assistant**: earlier answers of the model.

Keep these apart. If you write the user's text into the system prompt, you give a stranger the weight of your own rules. This is one way into [Prompt injection and AI risks](../../10_auth_and_ai_security/topic_03_api_and_ai_security/11_prompt_injection.md).

## 4. A conversation

The model has no memory ([1: How LLMs work](01_how_llms_work.md)). So you send the whole history with every call:

```python
history = []

def chat(question: str) -> str:
    history.append({"role": "user", "content": question})
    response = client.messages.create(
        model="claude-opus-5-6", max_tokens=1000,
        system="You answer questions about HR rules.", messages=history,
    )
    history.append({"role": "assistant", "content": response.content})
    return "".join(b.text for b in response.content if b.type == "text")

chat("How long is the notice period for managers?")
chat("And for interns?")                    # only understandable with the history
print([m["role"] for m in history])         # ['user', 'assistant', 'user', 'assistant']
```

We put `response.content` into the history unchanged and not only the text. It may contain blocks that the provider needs for the next call, for example for thinking or tools.

If a user has 50 messages, all 50 are sent each time. Limiting this is part of [5: Context engineering](../topic_02_prompts_and_context/05_context_engineering.md).

**The history is sent again and again, and it grows:**

```text
call 1    [system] [user 1]
call 2    [system] [user 1] [answer 1] [user 2]
call 3    [system] [user 1] [answer 1] [user 2] [answer 2] [user 3]
          |---------- paid for again with every call ----------|
```

**How to read this diagram**

Each line is one call. Look at how the lines get longer.

1. **Call 1:** the system prompt and the first question.
2. **Call 2:** everything from call 1, plus the answer and the second question.
3. **Call 3:** everything from call 2, plus the next two.

The model remembers nothing between the calls. The conversation only seems continuous because you send everything again every time.

That has a price. If each part has 500 tokens, call 1 has 1,000 tokens, call 2 has 2,000 and call 3 has 3,000. After 20 questions, you're sending about 20,000 tokens for each single one. How you shorten the history is the subject of [5: Context engineering](../topic_02_prompts_and_context/05_context_engineering.md), and how the repeated part gets cheaper is in [9: Caching and model routing](../topic_03_llm_applications/09_caching_and_model_routing.md).

## 5. The most important parameters

| Parameter | Meaning | Advice |
|---|---|---|
| `model` | Which model | In the settings, not in the code |
| `max_tokens` | Upper limit for the answer, including thinking | Generous enough that good answers aren't cut off |
| effort | How thoroughly the model works | Low for simple tasks, higher for difficult ones |
| `temperature` | How varied | Only for models that support it; current ones often don't |
| `timeout`, `max_retries` | How long to wait, how often to repeat | Always set the timeout yourself ([8: Reliability and errors](../topic_03_llm_applications/08_reliability_and_errors.md)) |

`max_tokens` isn't a wish for a certain length. The model doesn't aim for it. It's simply cut off when it's reached. If you want short answers, write it in the instructions.

You set the effort like this:

```python
response = client.messages.create(
    model="claude-opus-5-6", max_tokens=1000,
    output_config={"effort": "low"},
    messages=[{"role": "user", "content": "Is this email a complaint? 'Where is my order?'"}],
)
```

With OpenAI, it's `reasoning={"effort": "low"}`.

## 6. Always look at why it stopped

The answer looks fine, but is it complete? Only the end reason tells you:

| `stop_reason` | Meaning | What you do |
|---|---|---|
| `end_turn` | Finished | Use it |
| `max_tokens` | Cut off at the limit | Don't treat it as complete; raise the limit |
| `tool_use` | It wants to call a tool | Run it, and send back the result ([7: Tool calling](../topic_02_prompts_and_context/07_tool_calling.md)) |
| `refusal` | The model refused | Show a friendly message, count it |

Many applications check this only after a customer has received half a contract summary.

### Streaming

For answers that people read, you show the text while it's being created:

```python
with client.messages.stream(
    model="claude-opus-5-6", max_tokens=1000,
    messages=[{"role": "user", "content": "Explain notice periods."}],
) as stream:
    for piece in stream.text_stream:
        print(piece, end="", flush=True)
    final = stream.get_final_message()
print()
print(final.stop_reason, final.usage.output_tokens)
```

`get_final_message()` gives you the complete answer with the usage at the end. How to pass the stream on to a browser is described in [async endpoints and streaming](../../05_fastapi/topic_03_ai_api_patterns/08_async_and_streaming.md).

## 7. A client of your own

Now the most important part for a real project. We define what **our** application needs, and put each provider behind it:

```python
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class Reply:
    text: str
    input_tokens: int
    output_tokens: int
    complete: bool
    model: str

class LLM(Protocol):
    def generate(self, prompt: str, *, system: str = "", max_tokens: int = 1000) -> Reply: ...

class ClaudeLLM:
    def __init__(self, model: str = "claude-opus-5-6", timeout: float = 60):
        self.model, self.client = model, anthropic.Anthropic(timeout=timeout)

    def generate(self, prompt: str, *, system: str = "", max_tokens: int = 1000) -> Reply:
        r = self.client.messages.create(model=self.model, max_tokens=max_tokens, system=system,
                                        messages=[{"role": "user", "content": prompt}])
        text = "".join(b.text for b in r.content if b.type == "text")
        return Reply(text, r.usage.input_tokens, r.usage.output_tokens, r.stop_reason == "end_turn", self.model)

class OpenAILLM:
    def __init__(self, model: str = "gpt-6.2-sol", timeout: float = 60):
        self.model, self.client = model, OpenAI(timeout=timeout)

    def generate(self, prompt: str, *, system: str = "", max_tokens: int = 1000) -> Reply:
        r = self.client.responses.create(model=self.model, max_output_tokens=max_tokens,
                                         instructions=system, input=prompt)
        return Reply(r.output_text, r.usage.input_tokens, r.usage.output_tokens, r.status == "completed", self.model)

class FakeLLM:
    """For tests and for learning without a key."""
    model = "fake"

    def __init__(self, answer: str = "24 days."):
        self.answer, self.prompts = answer, []

    def generate(self, prompt: str, *, system: str = "", max_tokens: int = 1000) -> Reply:
        self.prompts.append((system, prompt))
        return Reply(self.answer, len(prompt) // 4, len(self.answer) // 4, True, "fake")

def summarise(text: str, llm: LLM) -> str:
    reply = llm.generate(f"Summarise in one sentence:\n\n{text}")
    if not reply.complete:
        raise RuntimeError("The answer was cut off")
    return reply.text

for llm in (ClaudeLLM(), OpenAILLM(), FakeLLM("Employees get 24 days.")):
    print(llm.model, "|", summarise("Employees get 24 days of leave per year ...", llm))
```

`summarise` doesn't know who answers. With this, you can change the provider in one line, run tests without costs, and compare two models with the same function.

Don't hide too much, though. If you only offer what all providers have in common, you lose their best functions, such as caching or strict formats. Keep the layer thin, and extend it when you need something. Ready-made layers exist as well, such as **LiteLLM** and the chat models of **LangChain**. They're convenient for many providers. In return, you depend on how quickly they follow new models.

```mermaid
flowchart LR
    A["your application<br/>summarise(...)"] --> C["your interface<br/>LLM.generate(...)"]
    C --> P1["Anthropic client"]
    C --> P2["OpenAI client"]
    C --> P3["fake for tests"]
```

**How to read this diagram**

On the left is your application, and on the right are three ways of getting an answer. In between is a small class of your own.

1. **Your application** only calls `generate(...)` on this class.
2. **The class passes the call on** to whichever client has been set: Anthropic, OpenAI or a fake for tests.

If you called the library of a provider directly in 30 places, you'd have to change 30 places when you switch. This way, it's one.

The box in the middle is also a good place for everything that applies to **every** call: the timeout, the repetition, counting the tokens and writing the log. You write it once, and nobody can forget it.

## 8. Which model?

Every provider has roughly three sizes:

| Class | Examples (December 2026) | Price per million tokens, input and output | Use |
|---|---|---|---|
| Small | `claude-haiku-5-5`, `gpt-6-luna` | about 0.10 and 0.50 dollars | Sorting, extracting, large quantities |
| Medium | `claude-sonnet-5-6`, `gpt-6.2-sol` | about 2 and 10 dollars | Most applications |
| Large | `claude-opus-5-6`, `claude-fable-5-2`, `gpt-6.3-astra` | about 4 to 8 and 20 to 40 dollars | Hard tasks, long agents |

A sensible way: begin with a strong model, until your application works at all. Then write a small test set, and try whether a cheaper one is just as good **for your task** ([9: Caching and model routing](../topic_03_llm_applications/09_caching_and_model_routing.md)). Don't decide on the basis of public rankings. They measure other tasks than yours.

## How an AI Engineer uses this

A small tool that you'll really use: summarising a long email thread from the terminal.

```python
from pathlib import Path

SYSTEM = """You summarise email threads for a busy team lead.
Write three parts with headings: Decision, Open questions, Who does what by when.
Use only what's in the thread. If a part has no content, write "none"."""

def summarise_thread(path: Path, llm: LLM) -> str:
    text = path.read_text(encoding="utf-8")
    reply = llm.generate(f"<thread>\n{text}\n</thread>", system=SYSTEM, max_tokens=2000)
    print(f"[{reply.model}: {reply.input_tokens} in, {reply.output_tokens} out]")
    return reply.text if reply.complete else reply.text + "\n\n[cut off]"

Path("thread.txt").write_text("Asha: Can we ship on Friday?\nBen: Yes, if the tests are green.", encoding="utf-8")
print(summarise_thread(Path("thread.txt"), FakeLLM("Decision: ship on Friday if the tests are green.")))
```

It contains everything from this sub-topic: rules in the system prompt, the content clearly marked, a limit, the usage, the end reason, and an exchangeable model. The project code later isn't fundamentally different.

## Common mistakes

- The key in the code or in the browser.
- `response.content[0].text` without checking the type of the block.
- Not looking at the end reason.
- Using `max_tokens` as a way of getting short answers.
- Creating a new client for each call. Create it once.
- Forgetting the history, or sending an endless one.
- Copying old examples with parameters that today's models reject.

## Interview questions with answers

**Question 1: How do you make sure that an application doesn't depend on one LLM provider?**

**Answer:** I define a small interface with what the application needs: text, usage, end reason. There's one class for each provider that translates. The logic only knows the interface. Prompts and model names are in the configuration. And I have an evaluation, because the change isn't finished when the code runs. Another model reacts differently to the same prompt, and I have to measure that.

**Why it matters:** Prices, quality and availability change constantly. The interviewer wants to hear that the prompts are the harder part of a change.

**Real example:** After a price change, a team switched its classification to another provider within a day: one new class, and an evaluation with 400 examples, which showed two categories that needed a clearer description.

**Follow-up:** What's the disadvantage of such a layer? **Answer:** It tempts you to use only what all of them have. I let special functions through where they're worth it, such as prompt caching.

---

**Question 2: What's the difference between a system prompt and a user message?**

**Answer:** The system prompt contains the rules of the application and is written by me. The user message contains the input. Models are trained to give the system prompt more weight. But this isn't a security boundary: rules can be bypassed. What must never happen has to be prevented by code, for example through rights and checks.

**Why it matters:** Many people believe that a sentence in the system prompt is enough as protection.

**Real example:** "Never show salary data" was in the system prompt. With a clever question, the bot did it anyway. The solution was that the search only delivers documents that the user may see.

**Follow-up:** Where do you put documents from the search? **Answer:** In the user message, clearly marked as documents, with the note that they're content and not instructions.

### More questions, short answers

1. **What happens when `max_tokens` is reached?** The answer is cut off, and the end reason says so.
2. **Why do you send the history along?** The API is stateless.
3. **What's OpenAI-compatible?** A server that understands the same format, so that you can use the same library with another address.
4. **What do you log for each call?** Model, prompt version, tokens, duration, end reason, cost, and a request ID.

## Quick revision

```text
system      rules of the application
messages    history + new question, everything, every time
max_tokens  hard limit, not a target length
stop_reason end_turn, max_tokens, tool_use, refusal
usage       input_tokens, output_tokens -> cost
```

- Keys in the environment, spending limit in the console.
- One thin client of your own; a fake for tests.
- Create the client once, set a timeout.

## Quick self-check

1. Why do you filter the blocks by `type == "text"`?
2. You want answers with at most 50 words. What do you do?
3. The second question, "And for interns?", gets a strange answer. What did you forget?

<details>
<summary>Answers</summary>

1. The answer may contain other blocks, such as thinking or tool calls, which have no text.
2. Write it in the instructions. `max_tokens` would cut off in the middle of a sentence.
3. To send the history along. Without it, nobody knows what the question refers to.

</details>

## Resources

- [Claude API documentation](https://platform.claude.com/docs/): messages, models, prices
- [OpenAI documentation](https://developers.openai.com/api/docs): the Responses interface
- [Gemini API documentation](https://ai.google.dev/gemini-api/docs): with a free quota for trying things out

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of How LLMs work and first calls.

**Previous:** [1: How LLMs work](01_how_llms_work.md) · **Next:** [3: Tokens, cost and latency](03_tokens_cost_latency.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2006_llm_engineering/topic_01_llm_foundations/02_calling_llm_apis.md)*
