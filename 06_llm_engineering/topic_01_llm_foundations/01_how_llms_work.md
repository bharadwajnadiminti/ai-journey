# 1: How LLMs work

**[Topic 1: How LLMs work and first calls](../README.md#topic-1-how-llms-work-and-first-calls)** · **Sub-topic 1 of 12** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [Services and production (APIs with FastAPI)](../../05_fastapi/topic_03_ai_api_patterns/11_services_and_production.md) · **Next:** [2: Calling LLM APIs](02_calling_llm_apis.md)

---

## Overview

A large language model (LLM) does one single thing: it calculates which piece of text probably comes next. It does this again and again, and from this, answers, code and summaries are created. If you understand this one mechanism, you'll understand nearly everything that surprises people about these models: why they invent things, why the same question gets different answers, why they're bad at counting letters, and why the price depends on the length.

**After this sub-topic you can**

- explain what a token is, and how a model writes an answer
- describe what happens in training, and what a model "knows" afterwards
- say what the context window is and what doesn't fit in it
- explain why a model invents facts, and what helps against it
- distinguish between the model and the application around it

**Why an AI Engineer needs it:** you won't build a model yourself. But every decision in your application rests on these basics. Whoever thinks that a model "looks something up" builds a different system, and a worse one, than someone who knows that it continues text.

You don't need any mathematics here. The inside of the network comes later, in [Attention and transformers](../../13_ml_and_deep_learning/topic_03_transformers/09_attention_and_transformers.md).

## 1. Text becomes tokens

A model doesn't see letters or words. It sees **tokens**: pieces of text that appear often. Common words are one token, and rare ones are made up of several:

```text
"The notice period is 60 days."
 The | notice | period | is | 60 | days | .             7 tokens

"Kündigungsfrist"
 K | ünd | igungs | fr | ist                            about 5 tokens
```

Each token has a number. The model only calculates with these numbers.

A rule of thumb for English: **1 token is about 4 characters, or 100 tokens are about 75 words.** For Hindi, Tamil or German, you need more tokens for the same content, and for code and JSON as well. How to count exactly comes in [3: Tokens, cost and latency](03_tokens_cost_latency.md).

From this, some strange weaknesses follow. "How many r's are in strawberry?" is difficult for a model, because it sees two or three pieces and not the letters. Newer models get it right more often, because they've learned to spell the word out first. But the reason for the weakness is still the same.

## 2. One token after the other

This is the core of it:

```mermaid
flowchart LR
    A["All the text so far"] --> M["Model"]
    M --> P["A probability for every<br/>possible next token"]
    P --> C["Choose one"]
    C --> D{"End token?"}
    D -->|"no"| E["Append it to the text"] --> A
    D -->|"yes"| F["Done"]
```

**How to read this diagram**

This is a loop. A model doesn't write a whole answer. It only ever chooses the next token.

1. **All the text so far** goes in: your prompt and what it has already written.
2. **The model calculates** a probability for every possible next token.
3. **One is chosen.**
4. **Is it the end token?** This is a special mark that means "finished".
5. **No:** the token is added to the text, and everything starts again from the beginning.
6. **Yes:** done.

An answer with 300 tokens is therefore 300 rounds. This explains three things: why long answers take longer, why streaming is possible at all, and why the model can't go back and correct its third sentence when it notices a mistake in the tenth.

Let's build this in small. This "model" has only counted which word follows which in three sentences. It's tiny, but the loop is the same as in a large model:

```python
import random
from collections import Counter, defaultdict

texts = [
    "the notice period is 60 days . END",
    "the notice period is 30 days for interns . END",
    "the leave period is 24 days . END",
]

follows = defaultdict(Counter)
for text in texts:
    words = text.split()
    for current, following in zip(words, words[1:]):
        follows[current][following] += 1

def probabilities(word: str) -> dict[str, float]:
    counts = follows[word]
    total = sum(counts.values())
    return {w: round(n / total, 2) for w, n in counts.items()}

print(probabilities("the"))         # {'notice': 0.67, 'leave': 0.33}
print(probabilities("is"))          # {'60': 0.33, '30': 0.33, '24': 0.33}

def generate(start: str, seed: int, most_likely: bool = False) -> str:
    rng, result = random.Random(seed), start.split()
    while result[-1] != "END" and len(result) < 20:
        options = probabilities(result[-1])
        if most_likely:
            word = max(options, key=options.get)
        else:
            word = rng.choices(list(options), weights=list(options.values()))[0]
        result.append(word)
    return " ".join(result[:-1])

print(generate("the notice", seed=8))
print(generate("the notice", seed=5))
print(generate("the notice", seed=1, most_likely=True))
```

```text
the notice period is 60 days .
the notice period is 24 days for interns .
the notice period is 60 days .
```

Look at the second sentence: "the notice period is 24 days for interns". It's in none of the three texts. Every step was plausible, but the result is wrong. **This is exactly how a large model invents things.** It isn't lying, and it isn't broken. It has chosen a probable continuation, and nobody has checked whether it's true.

The great difference: this little model only looks at the last word. An LLM takes into account the whole text so far, up to hundreds of thousands of tokens. That's why it stays on the topic, understands instructions and can answer questions about a document.

## 3. Choosing: always the same or varied

There are two ways of choosing from the probabilities. Always the most likely one: this is steady. Or drawing at random according to the weights: this is varied. The classic setting for this is called **temperature**:

- `0`: practically always the most likely token
- `1`: as in the training
- higher: rarer tokens get a better chance

```python
import math

def with_temperature(probs: dict[str, float], temperature: float) -> dict[str, float]:
    if temperature == 0:
        best = max(probs, key=probs.get)
        return {w: float(w == best) for w in probs}
    weights = {w: math.exp(math.log(p) / temperature) for w, p in probs.items()}
    total = sum(weights.values())
    return {w: round(v / total, 2) for w, v in weights.items()}

probs = {"days": 0.7, "weeks": 0.2, "bananas": 0.1}
for t in (0, 0.5, 1, 2):
    print(t, with_temperature(probs, t))
# 0 {'days': 1.0, 'weeks': 0.0, 'bananas': 0.0}
# 0.5 {'days': 0.91, 'weeks': 0.07, 'bananas': 0.02}
# 1 {'days': 0.7, 'weeks': 0.2, 'bananas': 0.1}
# 2 {'days': 0.52, 'weeks': 0.28, 'bananas': 0.2}
```

Two things you should know about it:

- **Even at 0, the answers aren't guaranteed to be identical.** The calculations run in parallel on many processors, and tiny rounding differences can change the choice. So never build anything that relies on getting exactly the same text.
- **Many of the newest models no longer accept this setting.** The current Claude models, for example, return an error if you send `temperature`, and models that "think" before answering often ignore or refuse it. There, you control the behaviour through the instructions and through how much effort the model should make. For older and for open models, it still matters.

**The same three words with a different temperature:**

```text
           temperature 0.5           temperature 1          temperature 2

days       ##################        ##############         ##########
weeks      #                         ####                   ######
bananas                              ##                     ####

           nearly always "days"      as learned             bananas get a real chance
```

**How to read this diagram**

The prompt was something like "The notice period is 60", and three words are possible next. The bars show how likely each of them is. There are three columns for three temperatures.

1. **Temperature 0.5:** "days" gets nearly everything. The answers are nearly the same every time.
2. **Temperature 1:** the probabilities as the model has learned them. "weeks" is chosen now and then.
3. **Temperature 2:** the differences get smaller. Even "bananas" gets a real chance.

So the temperature doesn't change what the model knows. It only changes how daring the choice is.

For extracting data and for classification, take a low one. For ideas or advertising texts, take a higher one. And note that some new models no longer allow you to set it at all.

## 4. How a model learns

```mermaid
flowchart LR
    A["Pre-training<br/>enormous amounts of text,<br/>guess the next token"] --> B["Base model<br/>can continue text"]
    B --> C["Fine-tuning with examples<br/>question and good answer"]
    C --> D["Learning from ratings<br/>and from checkable tasks"]
    D --> E["Assistant<br/>follows instructions,<br/>uses tools, reasons"]
```

**How to read this diagram**

This is the way from an empty model to an assistant. Read it from left to right.

1. **Pre-training:** the model reads enormous amounts of text and always guesses the next token. This takes months and costs millions.
2. **The result is a base model.** It can continue a text, but it doesn't answer. If you write "What is RAG?", it may continue with "What is chunking? What is an embedding?", like a list of exam questions.
3. **Fine-tuning with examples:** it sees many pairs of a question and a good answer, and learns the form of a conversation.
4. **Learning from ratings:** people or programs rate its answers, and it does more of what was rated well.
5. **The assistant** follows instructions, uses tools and reasons.

Its knowledge comes nearly completely from step 1. That's why it ends on a certain day, and why it doesn't know your company's documents.

1. **Pre-training.** The model reads trillions of tokens: websites, books, code. For each piece, it guesses the next token, and its billions of numbers, the **parameters** or **weights**, are adjusted a little. After months on thousands of processors, it has taken on grammar, facts, programming languages and patterns of reasoning, because all of this helps it to guess better.
2. **Fine-tuning.** The result continues text, but it isn't an assistant. To "What is the capital of France?" it might add another quiz question. With examples of questions and good answers, it learns to answer.
3. **Learning from feedback.** People or other models rate answers. For tasks with a checkable result, such as mathematics and code, the model gets a reward when the result is right. This gave rise to the models that reason step by step before they answer.

For you, three conclusions matter:

- **The knowledge is frozen.** It ends with the training data, at the **knowledge cutoff**. The model knows nothing about what happened yesterday.
- **Your documents aren't in it.** Internal rules, customers, contracts: the model has never seen them.
- **It doesn't learn from your conversations.** The weights don't change while it's answering. If it seems to remember something, your application has sent the text along again.

## 5. The context window

All the model knows about your conversation is the text that you send with **this** request: instructions, documents, history, question. The maximum length is called the **context window**. Current large models take up to about a million tokens, and smaller and open ones often 32,000 to 256,000. The answer counts too.

A model has no memory between two requests. It's like a program that's started anew each time and gets everything as input. A chat only works because the application sends the whole history again each time. Two consequences:

- A long conversation gets more expensive with each message, because everything is sent and paid for again.
- When the window is full, something has to be left out. Your application decides what ([5: Context engineering](../topic_02_prompts_and_context/05_context_engineering.md)).

A large window isn't an invitation to send everything. With many documents, models overlook details more easily, it costs more, and it takes longer.

```text
+----------------------- context window ------------------------+
| instructions | documents | history | question | answer        |
+---------------------------------------------------------------+
                                                  ^
                                 the answer needs room here too

What isn't in the window doesn't exist for the model.
```

**How to read this diagram**

The box is the context window. Everything that's in it, the model sees all at once. It has a fixed size.

1. **Instructions, documents, history and question** come from you.
2. **The answer** needs room in the same box. That's what the `^` points to.

If the window has 200,000 tokens and your prompt has 199,000, only 1,000 are left for the answer. It's then cut off in the middle.

What isn't in the window doesn't exist for the model. It doesn't know your last conversation, and it doesn't know the document that you talked about yesterday. If it should know something, you have to put it in, with every single call. A large part of the work of an AI Engineer is deciding what goes into this box.

## 6. Why models invent things

A false statement that sounds convincing is called a **hallucination**. The reasons:

- The model is trained to continue plausibly. "I don't know" is rare in texts.
- Many tests reward guessing: a guessed answer is sometimes right, and an empty one never is.
- It doesn't know where a piece of knowledge comes from. "Read it a thousand times" and "read it once in a forum" feel the same.
- The question contains a false assumption ("Why was the leave cut to 20 days?"), and the model goes along with it.

What helps:

| Measure | Effect | More |
|---|---|---|
| Put the facts in the prompt | The model rephrases instead of remembering | [What RAG is and when to use it](../../07_rag/topic_01_retrieval_basics/01_rag_overview.md) |
| Demand sources | Statements can be checked | [Prompts, sources and refusals](../../07_rag/topic_02_better_retrieval/07_rag_answers.md) |
| Allow "I don't know" explicitly | Less guessing | [4: Prompting](../topic_02_prompts_and_context/04_prompting.md) |
| Leave calculations and queries to tools | Exact results | [7: Tool calling](../topic_02_prompts_and_context/07_tool_calling.md) |
| Measure | You know how often it happens | [Why evals, and error analysis](../../08_evals_and_observability/topic_01_measuring_quality/01_why_evals.md) |

It never disappears completely. So plan your application in such a way that a mistake is noticed and does no great harm.

## 7. Models that think first

Many current models write a longer train of thought before the visible answer. This is called **reasoning** or **thinking**. It works because of the mechanism above: each token builds on what's already been written. With intermediate steps in the text, the next step becomes easier to predict than if the solution had to come immediately.

The price: these tokens cost money and time too, although you often don't see them. For "classify this email", little thinking is enough. For "find the contradiction in these two contracts", more is worth it. Providers let you set this, usually under the name **effort**.

What a provider shows you of the thinking is usually only a summary. Don't treat it as a proof of how the model really reached its answer.

## 8. The model and the application

People say "ChatGPT" or "Claude" and mean an application: with a history, search, files, tools and rules. The **model** underneath it only has text (or images) as input and text as output. As an AI Engineer, you build the application:

```text
Model:        text in, text out. No memory, no internet, no access to your data.
Application:  instructions, history, search, tools, rights, checks, limits, logging, user interface
```

If somebody says "the AI has forgotten my name", you now know where the mistake is: in the application, which didn't send the name along.

## How an AI Engineer uses this

A head of department wants "a bot that knows our company". You translate the wish into the mechanism:

- **"It should know our rules."** The model hasn't seen them. We have to find the right passages and send them along: a search.
- **"It should know today's stock."** That changes by the minute. It has to call a database: a tool.
- **"It should remember what I said last week."** Our application has to store it and send it along: a memory.
- **"It must never say anything wrong."** Nobody can promise that. We show sources, let it say "I don't know", measure the error rate, and don't let it make decisions on its own.
- **"It should always answer in the same way."** The words will vary. What we can fix is the format and the facts.

Five sentences, and the project has a plan. This translation is the most valuable thing about this sub-topic.

## Common mistakes

- Believing that a model looks things up. Without a tool, it doesn't.
- Asking the model about itself ("which version are you?") and trusting the answer.
- Taking a confident tone as a sign of correctness.
- Assuming that it learns from corrections in the chat for the next user.
- Letting it calculate or count long lists instead of using code.
- Building tests that expect word-for-word the same answer.

## Interview questions with answers

**Question 1: Explain how an LLM creates an answer.**

**Answer:** The text is divided into tokens. From the whole text so far, the model calculates a probability for each possible next token. One is chosen and appended, and the whole thing repeats until an end token or the limit is reached. So the model has no plan stored anywhere and no database that it looks in. It continues text, using patterns from its training.

**Why it matters:** The answer shows whether you understand the basis for costs (per token), for latency (one after the other) and for hallucinations.

**Real example:** Because the output is created token by token, an answer that's twice as long takes about twice as long. Shortening the answers was the fastest way of making a slow chatbot quicker.

**Follow-up:** Why does the first token take longer? **Answer:** First, the whole prompt has to be processed. After that, each further token only builds on it.

---

**Question 2: Why do LLMs hallucinate, and what do you do about it?**

**Answer:** The model is trained on plausible continuations and not on truth, and guessing is often rewarded in training. If the fact is missing or rare, it still produces something that sounds right. I reduce it by providing the facts in the context, demanding sources, explicitly allowing "I don't know", and using tools for numbers. Then I measure how many statements aren't supported by the sources. For decisions with consequences, a person or a fixed rule checks.

**Why it matters:** It's the number one worry of every customer. "We'll use a better model" isn't enough as an answer.

**Real example:** An assistant invented paragraph numbers. After the change, it could only cite numbers that appear in the passages it was given, and the code checked this.

**Follow-up:** Does RAG solve the problem? **Answer:** No, it reduces it. The model can still misread the passages or fill gaps. And if the search delivers the wrong passage, the answer is wrong with a source.

### More questions, short answers

1. **What's a token?** A piece of text that the model works with, on average about 4 characters in English.
2. **What are parameters?** The numbers in the network that were adjusted in training.
3. **What's the knowledge cutoff?** The point in time at which the training data ends.
4. **What's a base model?** A model after pre-training. It continues text but doesn't follow instructions reliably.
5. **Does the model remember earlier chats?** No. The application has to store them and send them along.

## Quick revision

- An LLM predicts the next token, appends it and starts again.
- Knowledge is frozen, and your data isn't in it.
- No memory between requests: everything has to be in the context window.
- Hallucination = a plausible continuation without truth.
- Thinking tokens improve difficult answers and cost money.
- The model gives text. Everything else is your application.

## Quick self-check

1. The tiny model wrote "the notice period is 24 days for interns". Why, although this sentence appears nowhere?
2. A user says: "I told you my department yesterday." The bot doesn't know it. What's missing?
3. Why is a question about the number of letters in a word hard for a model?

<details>
<summary>Answers</summary>

1. Each single step is a continuation that it has seen. Put together, they give a sentence that nobody wrote. That's a hallucination in small.
2. A memory in the application. The model gets only what's sent with the current request.
3. It sees tokens, that is, pieces of words, and not individual letters.

</details>

## Resources

- [Andrej Karpathy: Deep Dive into LLMs](https://www.youtube.com/watch?v=7xTGNNLPyMI): a long, very understandable video for beginners
- [Jay Alammar: The Illustrated GPT-2](https://jalammar.github.io/illustrated-gpt2/): with many pictures
- [Hugging Face LLM course](https://huggingface.co/learn/llm-course): free, from the basics to training

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of How LLMs work and first calls.

**Previous:** [Services and production (APIs with FastAPI)](../../05_fastapi/topic_03_ai_api_patterns/11_services_and_production.md) · **Next:** [2: Calling LLM APIs](02_calling_llm_apis.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2006_llm_engineering/topic_01_llm_foundations/01_how_llms_work.md)*
