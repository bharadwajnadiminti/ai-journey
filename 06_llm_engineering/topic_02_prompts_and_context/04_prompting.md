# 4: Prompting

**[Topic 2: Prompts, context and output](../README.md#topic-2-prompts-context-and-output)** · **Sub-topic 4 of 12** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [3: Tokens, cost and latency](../topic_01_llm_foundations/03_tokens_cost_latency.md) · **Next:** [5: Context engineering](05_context_engineering.md)

---

## Overview

A prompt is the task description for a model. Good prompting has little to do with magic words. It's closer to what you do when you give a task to a new, capable colleague who knows nothing about your company: you explain the goal, give the background, show an example and say what the result should look like.

**After this sub-topic you can**

- write a prompt with a clear structure
- choose examples that really help
- improve a prompt step by step and not by gut feeling
- handle prompts like code: versioned, tested, reviewed
- recognise when a prompt is the wrong solution

**Why an AI Engineer needs it:** a prompt is the cheapest thing you can change. In an hour, it often brings more than a week of work on the infrastructure. But only if you measure whether it got better.

## 1. The colleague test

Read your prompt and ask: could a clever person who sees our company for the first time do the task well with it? If they would have to ask, the model would have to guess.

Before:

```text
Summarise this ticket.
```

After:

```text
Summarise this support ticket for the technician who takes over the case.

The technician knows our products, but not this customer. After reading, they should be able to
continue without opening the ticket.

Include: what the customer wants, what's been tried already, what's still open.
Leave out greetings and signatures.
At most 5 sentences. If something isn't clear from the ticket, say so instead of guessing.
```

What makes the difference: who reads the result, what for, what has to be in it, what doesn't, how long, and what to do in case of doubt.

Especially the **reason** helps. "At most 5 sentences, because the technician reads it on a phone" is better than the rule alone. From the reason, the model can also derive the right thing for cases that you didn't think of.

## 2. The parts of a good prompt

```mermaid
flowchart TD
    A["Role and goal<br/>who are you, what's it for"] --> B["Background and rules"]
    B --> C["Examples"]
    C --> D["Format of the output"]
    D --> E["The data, clearly marked"]
    E --> F["The actual question"]
```

**How to read this diagram**

A good prompt is built up from top to bottom.

1. **Role and goal:** who should the model be, and what's it for?
2. **Background and rules:** what does it need to know, and what isn't allowed?
3. **Examples:** two or three good ones often say more than a page of rules.
4. **Format of the output:** a list, JSON, or at most three sentences?
5. **The data, clearly marked,** for example between `<ticket>` and `</ticket>`. So the model can tell your instructions apart from somebody else's text.
6. **The actual question** at the end, directly before the answer.

The first four always stay the same, and belong in the system prompt. The last two change with every call. This order isn't only tidy. It also makes prompt caching possible, because the unchanged part is at the beginning ([9: Caching and model routing](../topic_03_llm_applications/09_caching_and_model_routing.md)).

```python
SYSTEM = """You classify incoming support tickets for a software company. Your result decides which
team gets the ticket, so a wrong category costs the customer several hours.

<categories>
billing: invoices, payments, refunds, prices
access: login, password, permissions, locked accounts
bug: something worked before or should work, and doesn't
question: how something is done, without an error
</categories>

<rules>
- Choose the category of the main request. If someone can't log in AND asks about an invoice, access
  comes first, because they can't continue without it.
- Write "unclear" if the ticket contains no request that can be recognised. Don't guess.
</rules>

<examples>
<example>
<ticket>Since the update this morning, the export button does nothing.</ticket>
<category>bug</category>
</example>
<example>
<ticket>Can I export my data as CSV? Couldn't find it.</ticket>
<category>question</category>
</example>
<example>
<ticket>I was charged twice in May.</ticket>
<category>billing</category>
</example>
</examples>

Answer only with the name of the category."""

def build_user_message(ticket: str) -> str:
    return f"<ticket>\n{ticket}\n</ticket>"

print(build_user_message("I can't log in, and the invoice is wrong too."))
```

The tags in angle brackets aren't a special language. They only show clearly where something begins and ends. You could also use headings. What matters is that data and instructions can be told apart.

## 3. Examples

Two or three examples often explain more than ten rules. This is called **few-shot prompting** (without examples: zero-shot). What makes good examples:

- **Show the difficult cases.** "Since the update, the export does nothing" and "Can I export?" look similar, and are different categories. This is where an example teaches something. An easy case teaches nothing.
- **Show variety.** If all examples are short, the model will think that long tickets are unusual. If three of four examples are "billing", it will choose this too often.
- **The format of the example is the format of the answer.** The model copies length, tone and punctuation. If an example contradicts your rule, the example usually wins.

Never take the examples from your test set. You'd be testing whether the model can copy.

## 4. Say what you want

"Don't use technical terms" leaves open what should be there instead. "Write so that somebody without IT knowledge understands it, and explain each term in half a sentence" gives a direction. The same applies to capital letters: with older models, people wrote `IMPORTANT: NEVER ...` everywhere. Current models follow instructions closely, and overdo it when it's shouted. A calm sentence with a reason works better.

If a rule really has to be kept without exception, don't rely on the prompt at all. Check it in the code.

## 5. Thinking before answering

For tasks with several steps, the answer gets better if the model first works it out. With current models, you no longer have to write "think step by step". They do it by themselves, and you control how much with the effort setting ([2: Calling LLM APIs](../topic_01_llm_foundations/02_calling_llm_apis.md)).

What's still useful is telling it what a good solution pays attention to: "First check whether the contract has an amendment. An amendment replaces the clause in the original." This is knowledge of your subject that the model doesn't have.

If you use a model without thinking, let it write down its reasoning first and then the result. The order matters: if the category comes first and the reason after it, the reason only justifies what's already been decided.

## 6. Divide it up

One prompt that's supposed to extract, check, translate and format does everything a bit. It's better to divide it into steps:

```mermaid
flowchart LR
    A["Contract"] --> B["Extract the facts<br/>as JSON"]
    B --> C["Check with code<br/>dates, sums, missing fields"]
    C --> D["Write the summary<br/>from the facts"]
```

**How to read this diagram**

A contract should be summarised. Instead of asking for everything at once, the work is divided into three steps.

1. **Extract the facts:** the model only looks for names, dates and amounts and returns them as JSON.
2. **Check with code:** is the end date after the start date? Does the sum add up? No model is needed for this, and code doesn't make careless mistakes.
3. **Write the summary** from the checked facts, and no longer from the whole contract.

If the summary contains a wrong date, you know where to look: is it already wrong in the JSON? Then step 1 is to blame. With a single large prompt, you'd only see that something is wrong at the end.

Each step can be tested on its own, you see where a mistake arises, and easy steps can use a smaller model. This is called **prompt chaining**. In return, there's more waiting time and more calls. So don't divide what already works.

## 7. Improving step by step

Without a measurement, changing prompts is like changing code without ever running it. The cycle:

1. Collect 20 to 50 real cases, with the right result for each.
2. Run the prompt over all of them, and count.
3. Read the **mistakes**, and group them. Which kind is the most frequent?
4. Change **one** thing that tackles exactly this kind.
5. Run everything again. Did other cases get worse?

```python
CASES = [
    ("Since the update, the export button does nothing.", "bug"),
    ("Can I export my data as CSV?", "question"),
    ("I was charged twice in May.", "billing"),
    ("I can't log in, and the invoice is wrong too.", "access"),
    ("hello??", "unclear"),
]

def fake_model_v1(ticket: str) -> str:                       # stands for a call with prompt v1
    text = ticket.lower()
    if "invoice" in text or "charged" in text:
        return "billing"
    return "bug" if "update" in text else "question"

def fake_model_v2(ticket: str) -> str:                       # with the rule "access comes first" and "unclear"
    text = ticket.lower()
    if "log in" in text:
        return "access"
    return "unclear" if len(text) < 10 else fake_model_v1(ticket)

def evaluate(classify) -> tuple[float, list]:
    wrong = [(t, expected, got) for t, expected in CASES if (got := classify(t)) != expected]
    return 1 - len(wrong) / len(CASES), wrong

for name, model in (("v1", fake_model_v1), ("v2", fake_model_v2)):
    score, wrong = evaluate(model)
    print(name, f"{score:.0%}", wrong)
```

```text
v1 60% [("I can't log in, and the invoice is wrong too.", 'access', 'billing'), ('hello??', 'unclear', 'question')]
v2 100% []
```

The list of mistakes told us exactly which two rules were missing. This is the kernel of all evaluation, and you'll meet it again in [Why evals, and error analysis](../../08_evals_and_observability/topic_01_measuring_quality/01_why_evals.md).

You can also let a model help: give it the prompt, the mistakes and the right results, and ask for suggestions. You then test these like your own.

```mermaid
flowchart LR
    A["20 to 50<br/>real cases"] --> B["run all of them"] --> C["read the<br/>mistakes"] --> D["change<br/>one thing"] --> B
    C -->|"good enough"| E["ship it, and keep<br/>the cases as a test"]
```

**How to read this diagram**

This is the work on a prompt, drawn as a circle. Start on the left.

1. **Collect 20 to 50 real cases,** also strange ones.
2. **Run all of them.**
3. **Read the mistakes.** Don't only count them. You'll notice that ten mistakes often have the same cause.
4. **Change one thing.** If you change three at once, you don't know which of them helped and which did harm.
5. **Back to step 2, again with all the cases.** A change that repairs case 7 often breaks case 12.
6. **Good enough:** publish it, and keep the cases. With the next change, or with a new model, they're your safety net.

The opposite would be to try out one example, see that it looks good, and stop. That's how most bad prompts come into being.

## 8. Prompts are code

Changing one word in a prompt can change the behaviour of a whole product. So treat it like code:

- **In the repository**, in its own file, not spread over strings in the middle of functions.
- **With a version**, which is logged with each call. When a user complains, you can see which version answered.
- **With a review and an evaluation** before it goes into production.
- **With a way back.**

```python
import hashlib
from string import Template

PROMPTS = {
    "classify@3": Template("Classify the ticket.\nLanguage of the customer: $language\n<ticket>\n$ticket\n</ticket>"),
}

def render(name: str, **values: str) -> tuple[str, str]:
    template = PROMPTS[name]
    fingerprint = hashlib.sha256(template.template.encode()).hexdigest()[:8]
    return template.substitute(values), f"{name}#{fingerprint}"      # substitute fails if a value is missing

text, version = render("classify@3", language="English", ticket="Costs { and } $5")
print(version.split("#")[0], "|", text.splitlines()[-2])      # classify@3 | Costs { and } $5
```

Why not simply an f-string or `.format`? If the ticket contains curly brackets, `.format` on the finished text can break. `Template.substitute` inserts values without looking at them, and complains if one is missing.

There are also tools for managing prompts, such as Langfuse ([Tracing and monitoring](../../08_evals_and_observability/topic_03_evals_in_production/08_tracing_and_monitoring.md)). They let colleagues without programming knowledge edit a prompt. This is convenient, but also dangerous if there's no evaluation in between.

## 9. When a prompt isn't the solution

| Problem | Better solution |
|---|---|
| The model doesn't know the fact | Give it the document ([What RAG is and when to use it](../../07_rag/topic_01_retrieval_basics/01_rag_overview.md)) |
| It calculates wrongly | A tool, or code ([7: Tool calling](07_tool_calling.md)) |
| The JSON is sometimes invalid | A strict format ([6: Structured output](06_structured_output.md)) |
| It must never do X | Rights and checks in the code |
| Thousands of examples of a special style | Perhaps fine-tuning ([Fine-tuning, RAG or a better prompt](../../14_fine_tuning_and_llmops/topic_01_fine_tuning/01_when_to_fine_tune.md)) |

A prompt with 80 rules in which one contradicts the other is a sign that it's covering up a problem from this table.

```mermaid
flowchart TB
    A{"What's wrong with the answer?"} -->|"a fact is missing"| B["give it the document: RAG"]
    A -->|"it calculates or looks up wrongly"| C["a tool"]
    A -->|"the format is broken"| D["structured output"]
    A -->|"it misunderstood the task"| E["now improve the prompt"]
```

**How to read this diagram**

The answer is bad, and you want to change the prompt. First ask what exactly is wrong with it.

1. **A fact is missing:** the model can't know your internal rules. No wording helps here. Give it the document, so RAG.
2. **It calculates or looks something up wrongly:** give it a tool. A calculator is always right.
3. **The format is broken,** for example a missing bracket: use structured output, which guarantees the form.
4. **It misunderstood the task:** only now does it help to improve the prompt.

Three of the four ways don't lead to the prompt. People often spend days on sentences such as "please be VERY careful with numbers", although a tool would solve the problem in an hour.

## How an AI Engineer uses this

You inherit a prompt with 1,900 words. It has grown over a year. For every complaint, somebody added a sentence. Nobody dares to touch it.

You do the following:

1. **Collect cases.** 60 real inputs with the desired result, also from the old complaints.
2. **Measure** the current state: 81 percent.
3. **Write anew**, from the goal, instead of repairing: 400 words, 4 examples. Result: 84 percent.
4. **Read the 10 mistakes.** Five come from a rule that was in the old prompt and is really needed. Add it: 92 percent.
5. The remaining ones are cases in which two colleagues disagree too. That isn't a problem of the prompt but of the definition. You talk to the department.

The new prompt is shorter, cheaper, better and understandable. And from now on, everybody can change it, because there's a test.

## Common mistakes

- Changing three things at once. Then you don't know which one helped.
- Testing with one example, and only with the one that failed.
- Contradictions: "be detailed" and "at most two sentences".
- Copying "secret" prompts from the internet, with "you are a world-class expert" and threats.
- Taking examples from the test set.
- Putting user text into the system prompt.
- Leaving a prompt as it is when the model changes. What helped the old one can harm the new one.

## Interview questions with answers

**Question 1: How do you go about improving a prompt?**

**Answer:** First I define what "good" is, with 20 to 50 real cases and the right result. I run the current prompt, read the mistakes and group them. Then I change one thing aimed at the most frequent group, and measure again over all cases. I keep versions, so that I can go back. When the remaining mistakes are cases in which people disagree as well, I clarify the definition instead of the prompt.

**Why it matters:** The method separates engineers from people who try things out.

**Real example:** A team argued for days about wordings. After an hour with 40 cases, it was clear that 70 percent of the mistakes came from one category whose description was missing.

**Follow-up:** How do you avoid tuning the prompt only to your cases? **Answer:** I keep part of the cases aside and use them only at the end, and I regularly add new ones from production.

---

**Question 2: When do you use few-shot examples?**

**Answer:** When the format or a borderline between cases is easier to show than to describe. I choose cases that are close together but have different results, and pay attention to variety, so that the model doesn't copy a coincidence such as the length. For simple tasks with a modern model, a clear description is often enough, and examples only cost tokens.

**Why it matters:** "More examples are better" isn't always true. Badly chosen ones do harm.

**Real example:** All three examples of a summary had exactly three sentences. After that, a 20-page contract was also summarised in three sentences.

**Follow-up:** What if you have 500 examples? **Answer:** Then I can search for the ones most similar to the current input and insert those (dynamic few-shot), or think about fine-tuning.

### More questions, short answers

1. **Zero-shot and few-shot?** Without and with examples in the prompt.
2. **Why the reasoning before the result?** Because each token builds on the previous ones. A reason that comes afterwards only justifies.
3. **Where do the data go?** Clearly marked, after the fixed rules.
4. **What's prompt chaining?** Dividing a task into several calls, with checks in between.

## Quick revision

- Goal, reader, reason, rules, examples, format, data, question.
- Say what should happen, not only what shouldn't.
- Examples: borderline cases, varied, in the right format.
- One change, all cases, compare.
- Version in the repository and in the log.
- What must be guaranteed belongs in the code.

## Quick self-check

1. Your examples all end with an exclamation mark. What will you see in the answers?
2. The prompt says "never give legal advice", and it happens anyway once in 500 times. What do you do?
3. After a change, 3 mistakes are gone, and 4 new ones are there. What do you do?

<details>
<summary>Answers</summary>

1. Exclamation marks. The format of the examples is copied.
2. A sentence in the prompt is no guarantee. Add a check of the output, or route such questions to a person.
3. Take it back, look at the 4 new ones, and find out why the change caused them. Then change it more precisely.

</details>

## Resources

- [Claude: prompt engineering overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview): with many examples
- [OpenAI: prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering): the view of another provider
- [Prompt Engineering Guide](https://www.promptingguide.ai/): a free collection of techniques

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Prompts, context and output.

**Previous:** [3: Tokens, cost and latency](../topic_01_llm_foundations/03_tokens_cost_latency.md) · **Next:** [5: Context engineering](05_context_engineering.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2006_llm_engineering/topic_02_prompts_and_context/04_prompting.md)*
