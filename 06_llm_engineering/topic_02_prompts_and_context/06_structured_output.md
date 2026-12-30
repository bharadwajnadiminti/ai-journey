# 6: Structured output

**[Topic 2: Prompts, context and output](../README.md#topic-2-prompts-context-and-output)** · **Sub-topic 6 of 13** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [5: Context engineering](05_context_engineering.md) · **Next:** [7: Tool calling](07_tool_calling.md)

---

## Overview

People can read free text. Programs need fields. With **structured output**, a model returns data in exactly the format you define: a category from a list, an amount as a number, a date. This turns "a text about an invoice" into a row in your database.

**After this sub-topic you can**

- define a schema with Pydantic and have it filled by a model
- explain what the guarantee of the provider covers, and what it doesn't
- describe fields so that the right thing ends up in them
- check the content, and repair or refuse it
- extract data from documents without inventing values

**Why an AI Engineer needs it:** most AI features in companies aren't chats. They read emails, invoices, contracts or tickets, and feed other systems. There, a format that's right in 98 percent of cases isn't enough.

You need Pydantic for this ([Pydantic](../../03_professional_python/topic_03_testing_and_design/09_pydantic.md)).

## 1. The old way and its problem

You could write "answer as JSON". That works most of the time. And then you get:

````text
Sure! Here is the JSON:
```json
{"vendor": "Acme", "total": "1.234,50 EUR",}
```
````

An introduction, a code block, a superfluous comma, and an amount as text. Your `json.loads` fails. All of this can be repaired, but there's a better way.

## 2. Schema plus Pydantic

```python
from datetime import date
from decimal import Decimal
from typing import Literal
import anthropic
from pydantic import BaseModel, Field

class Invoice(BaseModel):
    vendor: str = Field(description="Name of the company that sent the invoice")
    invoice_number: str | None = Field(description="As printed. null if there is none")
    invoice_date: date | None
    currency: Literal["EUR", "USD", "INR", "other"]
    total: float = Field(description="Final amount to be paid, including tax")

client = anthropic.Anthropic()
TEXT = "Acme GmbH, Invoice 2026-118, 4 May 2026. Net 1,000.00 EUR, VAT 190.00 EUR, total 1,190.00 EUR"

response = client.messages.parse(
    model="claude-opus-5-6",
    max_tokens=2000,
    messages=[{"role": "user", "content": f"Extract the invoice data.\n\n<invoice>\n{TEXT}\n</invoice>"}],
    output_format=Invoice,
)
if response.stop_reason != "end_turn":
    raise RuntimeError(f"No usable output: {response.stop_reason}")
invoice = response.parsed_output
print(type(invoice).__name__)          # Invoice
```

An example of the result:

```text
vendor='Acme GmbH' invoice_number='2026-118' invoice_date=datetime.date(2026, 5, 4) currency='EUR' total=1190.0
```

With OpenAI, it looks almost the same:

```python
from openai import OpenAI

response = OpenAI().responses.parse(
    model="gpt-6.2-sol",
    input=f"Extract the invoice data.\n\n<invoice>\n{TEXT}\n</invoice>",
    text_format=Invoice,
)
print(type(response.output_parsed).__name__)       # Invoice
```

What happens in the background? The library turns the class into a **JSON schema** and sends it along. The provider makes sure, while the answer is being created, that only tokens that fit the schema can be chosen. If a number has to come now, the model simply can't write a letter. This is called **constrained decoding**.

```python
import json
print(json.dumps(Invoice.model_json_schema()["properties"]["currency"]))
# {"enum": ["EUR", "USD", "INR", "other"], "title": "Currency", "type": "string"}
```

## 3. What's guaranteed, and what isn't

| Guaranteed by the format | Not guaranteed |
|---|---|
| Valid JSON | That the content is right |
| All required fields are there | That the amount is the final amount and not the net amount |
| Only values from the list | That the right one was chosen |
| Numbers are numbers | That the invoice number exists in the text |

There are also cases without a usable result: the answer was cut off (`max_tokens`), the model refused, or in rare cases the format couldn't be kept. So always check the end reason first.

Also note that not every rule of Pydantic reaches the model. Limits such as `gt=0`, `max_length` or patterns are only partly supported by the providers. The library checks them **afterwards** and raises an error if they're broken. So the check has to be handled by you.

```text
layer 1    the format        valid JSON, all fields, right types       done by the provider
layer 2    your rules        sums fit, date isn't in the future        done by your code
layer 3    the truth         is it really what the document says?      evals and people

Passing layer 1 says nothing about layer 3.
```

**How to read this diagram**

There are three layers, one below the other. On the right is who takes care of each of them.

1. **The format:** the answer is valid JSON, all the fields are there, and the total is a number. The provider guarantees this if you send along a schema.
2. **Your rules:** the individual amounts add up to the total, and the invoice date isn't in the future. A schema can't check this. Your code does it, for example with a Pydantic validator.
3. **The truth:** does the invoice really say 1,190? Only a comparison with the document shows this, so evals and samples checked by people.

The last line is what beginners often overlook. A perfectly formed JSON with a freely invented invoice number passes layer 1 without any problem.

## 4. Designing a schema

The schema is part of the prompt. The model reads the names and descriptions.

**Descriptive names.** `total_including_tax` is better than `amount2`.

**Always a way out.** If a value may be missing, the field has to be allowed to be `null`. Otherwise you force the model to invent one. The same applies to lists: include `"other"` or `"unclear"`. A missing way out is one of the most common reasons for invented data.

**Fixed lists instead of free text.** `Literal["bug", "question"]` and not `str`, or you'll get "Bug", "bug report" and "Error".

**Reasoning first.** Fields are filled in the order of the schema. If you want a short reason, put it **before** the result, so that it can influence it:

```python
class TicketDecision(BaseModel):
    evidence: str = Field(description="The words from the ticket that decide the category, quoted")
    category: Literal["billing", "access", "bug", "question", "unclear"]
    urgent: bool = Field(description="True only if the customer can't work at all")
```

**Flat instead of deep.** Three levels of nesting with 60 fields work worse than three calls with 20 fields each.

**No confidence as a number.** A field `confidence: 0.92` looks good, but the number is made up, just like the rest. If you need to know how reliable something is, measure it on test data, or check with rules.

## 5. Checking the content

The most valuable checks use the fact that data have to fit together:

```python
from pydantic import ValidationError, model_validator

class LineItem(BaseModel):
    description: str
    amount: Decimal

class CheckedInvoice(BaseModel):
    vendor: str
    items: list[LineItem]
    tax: Decimal
    total: Decimal

    @model_validator(mode="after")
    def sums_fit(self):
        expected = sum((i.amount for i in self.items), Decimal(0)) + self.tax
        if abs(expected - self.total) > Decimal("0.02"):
            raise ValueError(f"items plus tax give {expected}, but total is {self.total}")
        return self

def appears_in(value: str, source: str) -> bool:
    simplify = lambda s: "".join(ch for ch in s.lower() if ch.isalnum())
    return simplify(value) in simplify(source)

print(appears_in("2026-118", TEXT), appears_in("2026-119", TEXT))          # True False
try:
    CheckedInvoice(vendor="Acme", items=[{"description": "Work", "amount": "1000"}], tax="190", total="1090")
except ValidationError as error:
    print(error.errors()[0]["msg"])
# Value error, items plus tax give 1190, but total is 1090
```

- **Do the sums fit?** Finds reading mistakes in amounts.
- **Does the value appear in the text?** Finds invented numbers and names. A simple function, and one of the best protections against hallucinations.
- **Is it possible?** A date in the future, a negative amount, an unknown customer number.

## 6. Repairing

If a check fails, you can show the model its mistake and let it try again. Once or twice, not for ever:

```python
def extract(call, source: str, model_class, attempts: int = 2):
    messages = [{"role": "user", "content": f"Extract the data.\n\n<source>\n{source}\n</source>"}]
    for _ in range(attempts):
        answer = call(messages)                                      # returns JSON as text
        try:
            return model_class.model_validate_json(answer)
        except ValidationError as error:
            problems = "; ".join(f"{'.'.join(map(str, e['loc'])) or 'all'}: {e['msg']}" for e in error.errors())
            messages += [{"role": "assistant", "content": answer},
                         {"role": "user", "content": f"This is not right: {problems}. Read the source again and correct it. "
                                                     "Don't change values only to make the check pass."}]
    return None                                                       # to a person

answers = iter(['{"vendor":"Acme","items":[{"description":"Work","amount":"1000"}],"tax":"190","total":"1090"}',
                '{"vendor":"Acme","items":[{"description":"Work","amount":"1000"}],"tax":"190","total":"1190"}'])
result = extract(lambda messages: next(answers), "...", CheckedInvoice)
print(result.total)          # 1190
```

The sentence "don't change values only to make the check pass" is important. Otherwise the model sometimes adjusts the numbers until the sum is right. If the document itself contains a mistake, a person has to see it.

```mermaid
flowchart TD
    A["Document"] --> B["Model with schema"]
    B --> C{"Checks passed?"}
    C -->|"yes"| D["Store it"]
    C -->|"no, first time"| E["Try again with the mistake"] --> B
    C -->|"no, again"| F["A person checks"]
```

**How to read this diagram**

A document comes in at the top, and data should go into the database at the end.

1. **The model reads it** and returns fields according to the schema.
2. **The diamond:** do your checks pass?
3. **Yes:** store it.
4. **No, for the first time:** try again, and send along what's wrong, for example "the items add up to 1,090, but total is 1,190". With this hint, the model often finds its mistake.
5. **No, again:** a person looks at it. More attempts would only cost money, because the document itself is often unclear.

Without the limit in step 5, a badly scanned page would go round and round.

This path to a person isn't a defeat. If 93 percent run through automatically and 7 percent land on a list with a reason, that's a very good system.

## 7. Many entries from a long document

If a list with 200 entries should be extracted, models tend to skip some, or to stop early. It's better to divide the document, extract from each part, and put the results together. Let the number be counted, too: does the text say "42 items", and you have 39? Then something is missing.

For a table that already exists as a spreadsheet or as a real PDF table, a parser is more reliable and cheaper than a model.

## How an AI Engineer uses this

The accounting department receives 3,000 invoices a month as PDF. The pipeline:

1. Text from the PDF, or the page as an image if it's a scan ([10: Images, PDFs and audio](../topic_03_llm_applications/10_multimodal_input.md)).
2. A small model extracts into `CheckedInvoice`. Missing values are `null`.
3. Checks: sums, vendor known, invoice number not yet in the database, date plausible, values appear in the text.
4. If something fails: a second attempt with a larger model.
5. If it fails again: a list for a person, with the PDF next to the fields and the reason.
6. Every correction made by a person is stored. It becomes a new test case.

After a month, you evaluate **per field**: vendor 99 percent, total 98, invoice date 97, order number 88. Now you know that you have to work on the order number, and not on "the extraction". You show the description of this field to the accountants, and it turns out that suppliers use three different names for it. You add them to the description: 96 percent.

## Common mistakes

- Required fields for things that are sometimes missing.
- Trusting the content because the format is right.
- Not looking at the end reason. A cut-off answer isn't an "empty" one.
- `str` where a fixed list would be right.
- Repairing without a limit.
- Trusting a `confidence` that the model has estimated itself.
- One giant schema for everything.
- Money as `float` in your own calculations. Use `Decimal`.

## Interview questions with answers

**Question 1: How do you get reliable JSON from an LLM?**

**Answer:** With the structured output of the provider. I define a Pydantic model, it's sent as a schema, and the generation is restricted so that only fitting tokens are possible. I check the end reason, because the answer can be cut off or refused. Then I check the content: sums, plausibility, whether the values appear in the source. In case of errors, one more attempt with the error message, and after that a person.

**Why it matters:** The interviewer wants to hear the difference between a valid format and right content.

**Real example:** An extraction had valid JSON in 100 percent of cases, and in 6 percent, the net amount in the field for the total. Only the check of the sums found this.

**Follow-up:** What do you do with a model that doesn't support this? **Answer:** Describe the format with an example, cut out the JSON, check it with Pydantic and repeat with the error. For open models, servers such as vLLM can restrict the generation themselves.

---

**Question 2: How do you prevent the model from inventing values that aren't in the document?**

**Answer:** I allow `null` and say in the description when it should be used. I ask for the quoted passage for important fields. Then code checks whether the value appears in the text. And my test set contains documents in which fields are missing, because otherwise I would never see this mistake.

**Why it matters:** An invented value is worse than a missing one, because nobody notices it.

**Real example:** With a required field for the order number, a model regularly entered the invoice number. After allowing `null`, the invented ones disappeared.

**Follow-up:** Are there cases in which the check "appears in the text" fails even though it's right? **Answer:** Yes, with converted values, such as a date in another format. There, I compare after converting, or check the quoted passage.

### More questions, short answers

1. **What's constrained decoding?** While generating, only tokens that fit the schema are allowed.
2. **Why the evidence field before the result?** Fields are filled in order, and the evidence can then influence the decision.
3. **What do you do with 200 entries?** Divide the document, extract in parts, and count.
4. **Structured output or tool calling?** Structured output for the final answer, tools if the model should trigger an action.

## Quick revision

```python
response = client.messages.parse(model=..., max_tokens=..., messages=..., output_format=MyModel)
if response.stop_reason == "end_turn":
    data = response.parsed_output
```

- Format guaranteed, content not.
- `null` and `"other"` as ways out.
- Descriptions belong to the prompt.
- Check sums, plausibility and "appears in the text".
- One or two repairs, then a person.
- Measure per field.

## Quick self-check

1. A field `phone: str` is required, and the document contains no number. What happens?
2. The JSON is valid. Which three mistakes can it still contain?
3. Why shouldn't you use a self-estimated confidence for decisions?

<details>
<summary>Answers</summary>

1. The model is forced to write something, and invents a number or an empty phrase. `str | None` solves it.
2. A wrong value (net instead of total), an invented value, the wrong category.
3. It's also just generated text and isn't calibrated. Measured rates and checks are more reliable.

</details>

## Resources

- [Claude: structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs): supported parts of a schema
- [OpenAI: structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs): with Pydantic
- [Instructor](https://python.useinstructor.com/): a library for many providers, with repetitions

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Prompts, context and output.

**Previous:** [5: Context engineering](05_context_engineering.md) · **Next:** [7: Tool calling](07_tool_calling.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2006_llm_engineering/topic_02_prompts_and_context/06_structured_output.md)*
