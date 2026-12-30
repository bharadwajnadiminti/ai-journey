# Exercises for Topic 4: Object-oriented programming

[All topics](../../README.md)

**Sub-topics:** [13: Classes and objects](../13_classes_and_objects.md) · [14: Dataclasses](../14_dataclasses.md) · [15: Inheritance and composition](../15_inheritance_and_composition.md) · [16: Dunder methods](../16_dunder_methods.md) · [17: Class methods, static methods and the MRO](../17_class_static_methods_mro.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

**Check yourself:** `python check.py 1` tests exercise 1 and tells you what's right and what isn't yet, without showing you the solution. `python check.py` tests everything that you've started. It finds your code by the names of the files and functions, so keep those.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | TokenBudget | [13](../13_classes_and_objects.md) | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Document | [14](../14_dataclasses.md) | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Swappable fake LLMs | [15](../15_inheritance_and_composition.md) | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | A collection of chunks | [16](../16_dunder_methods.md), [17](../17_class_static_methods_mro.md) | [`ex4.py`](ex4.py) | to do |
| Bonus | EvalRunner | [13](../13_classes_and_objects.md), [14](../14_dataclasses.md), [15](../15_inheritance_and_composition.md) | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: TokenBudget

**File:** [`ex1.py`](ex1.py) · **Sub-topics:** [13](../13_classes_and_objects.md)

Write a class that keeps track of how many tokens a user has used, and refuses to go over the limit.

**The full task**

```text
Build a class that tracks how many tokens a user has spent against a limit.

  class TokenBudget:
    __init__(self, user, limit)
        - store user and limit, and start used at 0
        - raise ValueError if limit is not positive
    spend(self, tokens)
        - raise ValueError if tokens is negative
        - raise ValueError if spending would go OVER the limit (don't change `used` then)
        - otherwise add tokens to used
    remaining(self)      -> tokens left
    percent_used(self)   -> used / limit as a float between 0 and 1
    __str__(self)        -> for example "asha: 400/1000 tokens used (40.0%)"

Then:
  1. Create budgets for two users with limits 1000 and 500.
  2. Spend 400 for the first user and 450 for the second. Print both with print().
  3. Try to spend 100 more for the second user inside try/except and print the error.
  4. Show that the second user's `used` did NOT change after the failed spend.
  5. Try TokenBudget("x", 0) inside try/except and print the error.

Hints:
  - Every method's first parameter is self. Read/write data with self.used, self.limit.
  - Check the "would go over" case BEFORE you add: if self.used + tokens > self.limit
  - In __str__, format the percentage with :.1%
```

**Hints**

- Check whether the new total would be too large before you add anything.

**Expected result**

- The first budget prints as "asha: 400/1000 tokens used (40.0%)" (with your own name), the second shows 450/500 and 90.0%.
- The failed spend prints an error, and the second user's `used` is still 450.
- A limit of 0 gives a ValueError.

---

## Exercise 2: Document

**File:** [`ex2.py`](ex2.py) · **Sub-topics:** [14](../14_dataclasses.md)

Write a dataclass for documents with a list of tags, a check for empty text, and a way to JSON and back.

**The full task**

```text
  @dataclass
  class Document:
      doc_id: str
      source: str
      text: str
      tags: list[str]  -> default: a NEW empty list for each document

  __post_init__: strip the text; raise ValueError if it's empty after stripping.
  word_count(self) -> number of words in text
  has_tag(self, tag) -> True/False (case-insensitive)

Then:
  1. Build a list of Document objects from `raw_docs` below. One of them has empty
     text: catch its ValueError, print a message, and skip it.
  2. Add the tag "important" to the FIRST document only. Print the tags of the first
     two documents to prove they don't share one list.
  3. Using comprehensions:
       - hr_docs: documents whose source is "hr_policy.pdf"
       - word_counts: dict {doc_id: word_count}
  4. Save all valid documents to "documents.json" as a list of dicts (asdict), indent=2.
  5. Load the file back and rebuild Document objects with Document(**data).
     Print how many were loaded and whether the first loaded one == the original first one.

Hints:
  - from dataclasses import dataclass, field, asdict
  - tags: list[str] = field(default_factory=list)
  - Dataclasses give you == for free.
```

**Expected result**

- Three documents are valid, and d3 is skipped with a message.
- Only the first document has the tag "important".
- Three documents are loaded from the file, and the first one == the original first one.

---

## Exercise 3: Swappable fake LLMs

**File:** [`ex3.py`](ex3.py) · **Sub-topics:** [15](../15_inheritance_and_composition.md)

Write a base class and three models that all have the same method, and use them in one loop.

**The full task**

```text
  class BaseLLM:
      __init__(self, name)            store name, and start self.calls at 0
      generate(self, prompt)          raise NotImplementedError
      ask(self, prompt)               add 1 to self.calls, then return self.generate(prompt)
      __repr__                        for example "EchoLLM(name='echo-1', calls=2)"  (use type(self).__name__)

  class EchoLLM(BaseLLM):             generate returns "echo: " + prompt

  class KeywordLLM(BaseLLM):
      __init__(self, name, answers)   call super().__init__(name), then store answers (a dict)
      generate(self, prompt)          return the answer for the first keyword found in the
                                      lower-cased prompt, else "I don't know"

  class PoliteLLM(EchoLLM):           generate returns the parent's answer + " Hope that helps!"
                                      (use super().generate(prompt))

Then:
  1. Make one of each (use the `answers` dict below for KeywordLLM).
  2. In ONE loop over all models, ask each of them every question in `questions`,
     printing  "<model name> | <question> -> <answer>".
  3. Print each model (uses __repr__) to show its call count.
  4. Show isinstance(polite_model, EchoLLM) and isinstance(polite_model, BaseLLM).
  5. Try BaseLLM("base").ask("hi") inside try/except NotImplementedError and print a message.

Hints:
  - The loop never checks which kind of model it has. That's polymorphism.
  - type(self).__name__ gives the class name as a string, even inside the base class.
```

**Expected result**

- 9 lines are printed, 3 for each model. The keyword model answers the first two questions and says "I don't know" to the third.
- Every model shows calls=3, and both isinstance checks are True.
- BaseLLM("base").ask("hi") ends in your message and not in a traceback.

---

## Exercise 4: A collection of chunks

**File:** [`ex4.py`](ex4.py) · **Sub-topics:** [16](../16_dunder_methods.md), [17](../17_class_static_methods_mro.md)

1. Write a class ChunkCollection that's created from a list of texts.
2. Make these work: len(c), c[0], c[-1], "some text" in c, a for loop, c == other, and c + other, which gives a new collection.
3. A slice such as c[1:3] returns a collection again and not a list.
4. Add a static method clean(text) that removes extra spaces, and a class method from_text(text, size) that cleans a text and cuts it into chunks of `size` words.
5. Write a mixin LogMixin. Its __init__ prints how many texts there are and then calls super().__init__(texts). Create class LoggedCollection(LogMixin, ChunkCollection) with nothing but pass in it.
6. Before you run it, write in a comment in which order Python searches the classes of LoggedCollection. Then check it with __mro__.

**Hints**

- With a slice, __getitem__ receives a slice object. isinstance(position, slice) tells you.
- In from_text, create the object with cls(...) and not with ChunkCollection(...). Why? The last point below shows it.
- c == "text" shouldn't crash. Return NotImplemented for types that you don't know.

**Expected result**

- ChunkCollection.from_text(text, 4) has 3 chunks, and the first one is "RAG adds documents to".
- type(c[1:3]).__name__ is ChunkCollection.
- type(LoggedCollection.from_text(text, 4)).__name__ is LoggedCollection.

---

## Bonus: EvalRunner

**File:** [`bonus.py`](bonus.py) · **Sub-topics:** [13](../13_classes_and_objects.md), [14](../14_dataclasses.md), [15](../15_inheritance_and_composition.md)

Write an evaluation that has a model and test cases, and find the better one of two models.

**The full task**

```text
Compare fake models on a small eval set, the way real teams compare real models.

  @dataclass
  class EvalCase:            question: str, expected: str

  @dataclass
  class EvalResult:          question: str, expected: str, predicted: str, correct: bool

  class EvalRunner:
      __init__(self, model, cases)     the runner HAS a model (composition) and a list of cases
      run(self) -> list[EvalResult]    ask the model each question; correct if the
                                       expected text appears in the prediction (case-insensitive)
      accuracy(self, results) -> float (0.0 for an empty list)
      report(self) -> dict             {"model": name, "accuracy": ..., "failures": [questions]}

Then:
  1. Copy (or import) BaseLLM and KeywordLLM from ex3. Make two KeywordLLM models with
     the two answer dicts below.
  2. Build EvalCase objects from `cases_data`.
  3. Run an EvalRunner for each model and print each report.
  4. Print which model won (highest accuracy). Bonus-bonus: use max(..., key=...).
  5. Save both reports to "model_comparison.json".

Hints:
  - "paris" in prediction.lower() is a simple "contains" check.
  - max(reports, key=lambda r: r["accuracy"])
```

**Expected result**

- The first model has an accuracy of 0.33 and fails for Japan and India. The second one has 1.0 and wins.
- model_comparison.json contains both reports.
