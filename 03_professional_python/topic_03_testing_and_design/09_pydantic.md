# 9: Pydantic

**[Topic 3: Testing, validation and design](../README.md#topic-3-testing-validation-and-design)** · **Sub-topic 9 of 18** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [8: Testing with pytest](08_pytest.md) · **Next:** [10: HTTP with httpx](10_http_with_httpx.md)

---

## Overview

Pydantic checks data that comes from outside: from a user, from an API, or from a model. You describe the expected form as a class, and Pydantic converts, checks, and gives a precise message for everything that doesn't fit.

**After this sub-topic you can**

- describe data as a `BaseModel` and set limits
- write your own rules
- get structured output from a model and check it
- load settings in a safe way

**Why an AI Engineer needs it:** FastAPI is built on Pydantic. The libraries of the big model providers accept Pydantic classes to describe the answer. LangChain, LangGraph and many agent frameworks use it for tools. Hardly any other library appears so often in the job descriptions of AI Engineers.

```mermaid
flowchart LR
    O["Data from outside<br/>JSON, form, model"] --> P{"Pydantic<br/>does it fit?"}
    P -->|"yes"| I["An object with<br/>the right types"]
    P -->|"no"| E["ValidationError<br/>says exactly what's wrong"]
    I --> A["Your code can<br/>rely on it"]
    E --> R["Repeat the call, or tell<br/>the user what's missing"]
```

**How to read this diagram**

On the left, data comes in that you can't trust: JSON from an API, a form, or the answer of a model.

1. **Pydantic compares it with your class.** Are all the fields there? Do the types fit? Are the numbers in the allowed range?
2. **Yes (upper way):** you get an object with the right types. A text "5" has become the number 5. From here on, your code can rely on it, and you don't need any more checks.
3. **No (lower way):** a `ValidationError` tells you exactly which field is wrong and why.
4. **Then you react:** repeat the call to the model, or tell the user what's missing.

So the check happens once, at the entrance. If you left it out, the wrong value would travel through the program, and an unclear error would appear somewhere else.

## 1. The problem: data from outside

As long as data comes from your own code, you know what's in it. But data from outside can contain anything: a request from a browser, a JSON file, and above all, **the answer of a model**. You ask for `{"score": 4}` and get `{"score": "four"}`, or `{"Score": 4}`, or a friendly sentence with JSON somewhere in the middle.

With what you know so far, you'd write 20 lines of `if`. **Pydantic** does it for you: you describe what the data should look like, and Pydantic checks it.

## 2. Your first model

```python
from pydantic import BaseModel

class Ticket(BaseModel):
    title: str
    priority: int
    tags: list[str] = []

ticket = Ticket(title="VPN broken", priority="2")
print(ticket)                  # title='VPN broken' priority=2 tags=[]
print(type(ticket.priority))   # <class 'int'>
```

It looks like a dataclass, but there are two differences.

First, Pydantic **checks the types when the program runs**. And second, it **converts** where it makes sense: the text `"2"` became the number `2`.

(Does `tags: list[str] = []` give you a bad feeling? Good! In a normal class, it would be the shared-list trap. Pydantic copies the default for each object, so here it's allowed.)

When something doesn't fit, you get an error that tells you everything at once:

```python
from pydantic import ValidationError

try:
    Ticket(priority="high")
except ValidationError as error:
    for problem in error.errors():
        print(problem["loc"], problem["msg"])
# ('title',) Field required
# ('priority',) Input should be a valid integer, unable to parse string as an integer
```

## 3. Setting limits with `Field`

```python
from typing import Literal
from pydantic import Field

class Review(BaseModel):
    sentiment: Literal["positive", "neutral", "negative"]
    score: int = Field(ge=1, le=5, description="1 is terrible, 5 is excellent")
    summary: str = Field(min_length=1, max_length=200)

print(Review(sentiment="positive", score=5, summary="Great."))
```

- `ge` means "greater than or equal", `le` means "less than or equal".
- `Literal` only allows these three words.
- `description` explains the field. It's not checked. But it's sent to the model when you ask for structured output, so write it as if for a person.

## 4. Your own rules

```python
from pydantic import field_validator

class Question(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def not_empty(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("the question is empty")
        return value

print(repr(Question(text="  What is RAG?  ").text))   # 'What is RAG?'
```

The function receives the value, and may check and change it. What it returns gets stored. If it raises a `ValueError`, Pydantic turns it into a clear error message.

## 5. From JSON and back

```python
text = '{"sentiment": "negative", "score": 2, "summary": "Delivery was late."}'

review = Review.model_validate_json(text)      # JSON text -> object
print(review.score)                            # 2
print(review.model_dump())                     # object -> dict
print(review.model_dump_json())                # object -> JSON text
```

| You have | You want | Method |
|---|---|---|
| JSON text | an object | `Review.model_validate_json(text)` |
| a dict | an object | `Review.model_validate(data)` |
| an object | a dict | `review.model_dump()` |
| an object | JSON text | `review.model_dump_json()` |

Models can also contain each other. That's how you describe larger structures:

```python
class Source(BaseModel):
    document: str
    page: int

class Answer(BaseModel):
    text: str
    sources: list[Source]

data = {"text": "24 days", "sources": [{"document": "hr.pdf", "page": 3}]}
answer = Answer.model_validate(data)
print(answer.sources[0].page)    # 3
```

## 6. Structured output from a model

This is the reason why every AI Engineer knows Pydantic. It can create a **description** of your class that a language model understands:

```python
schema = Review.model_json_schema()
print(schema["properties"]["score"])
# {'description': '1 is terrible, 5 is excellent', 'maximum': 5, 'minimum': 1, 'title': 'Score', 'type': 'integer'}
print(schema["required"])   # ['sentiment', 'score', 'summary']
```

You send this schema along with your question. The model answers with JSON that matches it, and you check the answer with the same class. If it still doesn't fit, you send the error message back and let it try again:

```python
def extract_review(text, model, attempts=3):
    prompt = f"Extract a review as JSON with this schema: {Review.model_json_schema()}\n\n{text}"
    for _ in range(attempts):
        reply = model(prompt)
        try:
            return Review.model_validate_json(reply)
        except ValidationError as error:
            prompt += f"\n\nYour last answer was invalid: {error}\nPlease correct it."
    raise ValueError("no valid answer from the model")

replies = iter([
    '{"sentiment": "bad", "score": 9, "summary": "late"}',        # wrong twice
    '{"sentiment": "negative", "score": 2, "summary": "late"}',   # right
])
print(extract_review("It came late.", model=lambda prompt: next(replies)))
# sentiment='negative' score=2 summary='late'
```

This pattern, "describe, ask, check, let it correct", is in almost every AI application.

```mermaid
flowchart LR
    A["your class<br/>Review"] -->|"becomes a JSON schema"| B["model"]
    B -->|"JSON text"| C{"Pydantic<br/>checks it"}
    C -->|"fits"| D["a Review object<br/>with the right types"]
    C -->|"doesn't fit"| E["ValidationError<br/>try again, or report it"]
```

**How to read this diagram**

Follow it from left to right. You want to get a rating from a model that your program can use.

1. **Your class `Review`** describes what you want, for example a score from 1 to 5 and a reason.
2. **A JSON schema is created from it.** That's a description of the fields that the model understands. You don't have to write it yourself.
3. **The model answers with JSON text.** It's still only a text.
4. **Pydantic checks it against the same class.** So the description and the check can never contradict each other.
5. **It fits:** you have a real `Review` object, and `review.score` is a number.
6. **It doesn't fit:** a `ValidationError`. Often, one more attempt helps if you send the error message along to the model.

The check stays necessary, even if the model usually answers correctly. With 10,000 calls, "usually" isn't enough.

## 7. Settings from environment variables

For configuration, there's an additional package, `pydantic-settings` (`uv add pydantic-settings`). It reads its values from environment variables. So that the example finds a key, set one in your terminal first. It doesn't have to be a real one.

**Windows (PowerShell):**

```powershell
$env:LLM_API_KEY = "test-key"
```

**Mac and Linux:**

```bash
export LLM_API_KEY="test-key"
```

And this is the program:

```python
from pydantic import SecretStr
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    llm_api_key: SecretStr
    llm_model: str = "small"
    timeout_seconds: float = 20

settings = Settings()                 # reads LLM_API_KEY, LLM_MODEL, TIMEOUT_SECONDS
print(settings.llm_api_key)           # **********
print(settings.llm_model)             # small
```

If the key is missing, the program stops right at the start with a clear message, and not an hour later in the middle of the night. `SecretStr` prevents the key from accidentally landing in a log. You get the real value with `settings.llm_api_key.get_secret_value()`.

## 8. Dataclass or Pydantic?

| Dataclass | Pydantic |
|---|---|
| Data from your own code | Data from outside: requests, files, models |
| No checking, no additional library | Checks and converts |
| For example, an internal `Chunk` | For example, `AskRequest`, `Review`, `Settings` |

## 9. Models inside models

Real data is nested. A field can itself be a model, or a list of models:

```python
from pydantic import BaseModel, Field, ValidationError

class Source(BaseModel):
    file: str
    page: int = Field(ge=1)

class Answer(BaseModel):
    text: str = Field(min_length=1)
    sources: list[Source] = []

good = Answer.model_validate({"text": "24 days", "sources": [{"file": "hr.pdf", "page": "3"}]})
print(good.sources[0].page + 1)          # 4

try:
    Answer.model_validate({"text": "", "sources": [{"file": "hr.pdf", "page": 0}]})
except ValidationError as error:
    for problem in error.errors():
        print(problem["loc"], problem["msg"])
# ('text',) String should have at least 1 character
# ('sources', 0, 'page') Input should be greater than or equal to 1
```

`loc` is the path to the wrong place: in `sources`, element 0, field `page`. With that, you can give the user or the model an exact message.

## 10. Unknown fields and strict types

Two settings decide how tolerant a model is:

```python
from pydantic import ConfigDict

class ToolArguments(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    city: str
    days: int = 1

for data in [{"city": "Delhi", "town": "x"}, {"city": "Delhi", "days": "3"}]:
    try:
        ToolArguments.model_validate(data)
    except ValidationError as error:
        print(error.errors()[0]["type"])
# extra_forbidden
# int_type
```

- By default, unknown fields are silently **ignored**. With `extra="forbid"`, they're an error. That's a good choice for settings and for the arguments of tools, because it uncovers typos.
- By default, `"3"` is **converted** to 3. With `strict=True`, it isn't. For the answers of a model, the tolerant version is usually more practical.

## How an AI Engineer uses this

A classification that's used in a program must only give answers that the program knows. A `Literal` and one additional rule take care of that:

```python
from typing import Literal
from pydantic import model_validator

class Ticket(BaseModel):
    category: Literal["refund", "delivery", "other"]
    confidence: float = Field(ge=0, le=1)
    reason: str = Field(description="One sentence why this category fits")

    @model_validator(mode="after")
    def unsure_means_other(self):
        if self.confidence < 0.5 and self.category != "other":
            raise ValueError("with a confidence below 0.5, use the category 'other'")
        return self

ticket = Ticket.model_validate_json('{"category": "refund", "confidence": 0.93, "reason": "Asks for money back"}')
print(ticket.category)                       # refund
print(Ticket.model_json_schema()["properties"]["category"]["enum"])
# ['refund', 'delivery', 'other']
```

The allowed categories are written down in one place. The schema passes them on to the model, the check uses them, and the type checker knows them. A `field_validator` looks at one field, a `model_validator` can compare several fields with each other.

What Pydantic can't do: it doesn't know whether the content is **true**. `{"days": 42}` is a perfectly valid object, even if the document says 24. For that, you need an evaluation.

## Common mistakes

- Using a dataclass for data from outside and assuming that the types are right.
- Believing that valid data is correct data.
- Catching the `ValidationError` and going on with an empty object. The error then appears much later in a different place.
- Asking for too much at once. Models make more mistakes with 30 nested fields than with 5 simple ones.

## Interview questions with answers

**Question 1: A model is supposed to return JSON, but sometimes it doesn't. What do you do?**

**Answer:** I define the structure as a Pydantic model and pass its schema to the API, if the service supports structured output. I check every answer with `model_validate_json`. If there's an error, I send the message back once or twice so that the model can correct itself. After that, there's a clear error or a fallback.

**Why it matters:** The answer goes into a database or triggers an action. Without a check, wrong data would spread unnoticed.

**Follow-up:** Is an answer correct if Pydantic accepts it?

**Answer:** No. The structure is right, but the content may still be invented. That needs rules of my own, such as comparing totals, and evaluations.

---

**Question 2: Dataclass or Pydantic model?**

**Answer:** A dataclass for my own data inside the program, Pydantic at the borders, where data comes in from outside. Pydantic checks and converts the types, a dataclass doesn't.

**Why it matters:** The question shows whether you know where wrong data can come from.

**Real example:** The body of a web request and the answer of a model are Pydantic models. A search hit that's passed around only inside is a dataclass.

**Follow-up:** Does the check cost much time? **Answer:** Hardly any in practice, because the core is written in Rust. Compared with a model call, it's negligible.

---

**Question 3: How does structured output work?**

**Answer:** You derive a JSON schema from your Pydantic class and send it along. The provider makes sure that the answer has this form, or the model tries its best. You check the answer with the same class, and if there's an error, you send back the message and repeat.

**Why it matters:** Programs need fixed fields and not free text. This is what makes it possible to use the answer of a model in a normal program.

**Real example:** From an invoice in free text, you get an object with number, currency and items, and it can go directly into a database.

**Follow-up:** Why check it anyway if the provider guarantees the schema? **Answer:** The answer can be cut off, the model can refuse, and your own rules, such as the sum of the items, aren't in the schema.

---

**Question 4: What do the field descriptions do?**

**Answer:** They become part of the schema, and the model reads them. So they're a piece of the prompt.

**Why it matters:** Often, a better description helps more than a longer prompt.

**Real example:** The field `date` came back in different formats. After adding `description="In the form YYYY-MM-DD"`, the problem was gone in nearly all the cases.

**Follow-up:** Is that enough as a safeguard? **Answer:** No. Also use the type `date` instead of `str`, so that Pydantic checks it.

### More questions, short answers

1. **What does Pydantic do that a dataclass doesn't?** It checks and converts the values at runtime, gives detailed errors, and can create a JSON schema.
2. **How do you get reliable JSON from a model?** Send a schema along, check the answer with Pydantic, and if there's an error, send the message back and let it correct itself, with a limited number of attempts.

## Quick revision

| Task | Code |
|---|---|
| From a dict | `Model.model_validate(data)` |
| From JSON | `Model.model_validate_json(text)` |
| To a dict, to JSON | `obj.model_dump()`, `obj.model_dump_json()` |
| Description for a model | `Model.model_json_schema()` |
| Limits | `Field(ge=0, le=1, min_length=1)` |
| Rule for one field | `@field_validator("name")` |
| Rule for several | `@model_validator(mode="after")` |
| Forbid unknown fields | `ConfigDict(extra="forbid")` |

## Quick self-check

1. What does `Ticket(title="x", priority="3").priority` give if `priority` is an `int` field?
2. Which method turns JSON text from a model into a Pydantic object?
3. What happens to unknown fields by default?
4. Valid JSON, all types right. Is the answer correct?

<details>
<summary>Answers</summary>

1. The number `3`, because Pydantic converts the text.
2. `model_validate_json`.
3. They're ignored. With `extra="forbid"`, they're an error.
4. Not necessarily. Pydantic checks the form, not the truth.

</details>

## Resources

- [Pydantic: models](https://docs.pydantic.dev/latest/concepts/models/): the official guide
- [Pydantic: validators](https://docs.pydantic.dev/latest/concepts/validators/): your own rules
- [Pydantic: fields](https://docs.pydantic.dev/latest/concepts/fields/): limits, defaults and descriptions
- [Settings management](https://docs.pydantic.dev/latest/concepts/pydantic_settings/): settings from the environment

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of Testing, validation and design.

**Previous:** [8: Testing with pytest](08_pytest.md) · **Next:** [10: HTTP with httpx](10_http_with_httpx.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_03_testing_and_design/09_pydantic.md)*
