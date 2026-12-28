# ai-journey

My way from data analytics into AI engineering: notes, exercises and projects, from the first line of Python to agents in production.

This branch, `learning`, holds what I've finished and the topic I'm working on now. When a topic is finished, the next one moves in here. The [`full-notes`](https://github.com/bharadwajnadiminti/ai-journey/tree/full-notes) branch has the complete notes for all 17 subjects.

**Contents:** [Now](#now) · [Covered](#covered) · [Progress](#progress) · [How it's built](#how-its-built) · [Projects](#projects) · [Running the code](#running-the-code)

## Now

**[Python basics](01_python_basics/README.md), Topic 4: Object-oriented programming**

- [13. Classes and objects](01_python_basics/topic_04_oop/13_classes_and_objects.md): `self`, `__init__`, methods, class and instance attributes, properties
- [14. Dataclasses](01_python_basics/topic_04_oop/14_dataclasses.md): `field(default_factory=...)`, `__post_init__`, frozen, converting to JSON
- [15. Inheritance and composition](01_python_basics/topic_04_oop/15_inheritance_and_composition.md): `super()`, polymorphism, abstract base classes, "has a" or "is a"
- [16. Dunder methods](01_python_basics/topic_04_oop/16_dunder_methods.md): `__len__`, `__getitem__`, `__call__`, `__eq__` and `__hash__`, `__enter__`, `__new__`
- [17. Class methods, static methods and the MRO](01_python_basics/topic_04_oop/17_class_static_methods_mro.md): `@classmethod`, `@staticmethod`, the diamond, what `super()` really does
- [Exercises](01_python_basics/topic_04_oop/exercises/tasks.md)

**After that:** [Environments and debugging](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/01_python_basics/README.md#topic-5-environments-and-debugging) (Python basics)

## Covered

3 topics with 12 sub-topics, and 20 exercises solved and reviewed.

**[Python basics](01_python_basics/README.md), Topic 1: Fundamentals**

- [x] [1. Setup and variables](01_python_basics/topic_01_fundamentals/01_setup_and_variables.md)
- [x] [2. Numbers and strings](01_python_basics/topic_01_fundamentals/02_numbers_and_strings.md)
- [x] [3. Lists and copies](01_python_basics/topic_01_fundamentals/03_lists_and_copies.md)
- [x] [4. Conditions and loops](01_python_basics/topic_01_fundamentals/04_conditions_and_loops.md)
- [x] [5. Dicts, tuples and sets](01_python_basics/topic_01_fundamentals/05_dicts_tuples_sets.md)
- [x] [Exercises](01_python_basics/topic_01_fundamentals/exercises/tasks.md): 10 of 10

**[Python basics](01_python_basics/README.md), Topic 2: Functions and modules**

- [x] [6. Functions and arguments](01_python_basics/topic_02_functions_and_modules/06_functions_and_arguments.md)
- [x] [7. Scope, lambda and functions as values](01_python_basics/topic_02_functions_and_modules/07_scope_and_lambda.md)
- [x] [8. Modules and packages](01_python_basics/topic_02_functions_and_modules/08_modules_and_packages.md)
- [x] [Exercises](01_python_basics/topic_02_functions_and_modules/exercises/tasks.md): 5 of 5

**[Python basics](01_python_basics/README.md), Topic 3: Data and errors**

- [x] [9. Comprehensions](01_python_basics/topic_03_data_and_errors/09_comprehensions.md)
- [x] [10. Exceptions](01_python_basics/topic_03_data_and_errors/10_exceptions.md)
- [x] [11. Files and paths](01_python_basics/topic_03_data_and_errors/11_files_and_paths.md)
- [x] [12. JSON and JSONL](01_python_basics/topic_03_data_and_errors/12_json_and_jsonl.md)
- [x] [Exercises](01_python_basics/topic_03_data_and_errors/exercises/tasks.md): 5 of 5

## Progress

| # | Subject | Topics covered |
|---|---|---|
| 1 | [Python basics](01_python_basics/README.md) | 3 of 5 |
| 2 | [Git and the command line](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#2-git-and-the-command-line) | 0 of 3 |
| 3 | [Professional Python](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/03_professional_python/README.md) | 0 of 5 |
| 4 | [SQL and databases](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#4-sql-and-databases) | 0 of 3 |
| 5 | [APIs with FastAPI](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#5-apis-with-fastapi) | 0 of 3 |
| 6 | [LLM engineering](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#6-llm-engineering) | 0 of 3 |
| 7 | [Retrieval-augmented generation](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#7-retrieval-augmented-generation) | 0 of 3 |
| 8 | [Evals and observability](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#8-evals-and-observability) | 0 of 3 |
| 9 | [Agents and MCP](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#9-agents-and-mcp) | 0 of 3 |
| 10 | [Authentication, authorisation and AI security](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#10-authentication-authorisation-and-ai-security) | 0 of 3 |
| 11 | [Docker and CI/CD](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#11-docker-and-cicd) | 0 of 2 |
| 12 | [AWS for AI engineering](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/12_aws/README.md) | 0 of 9 |
| 13 | [Machine learning and deep learning](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#13-machine-learning-and-deep-learning) | 0 of 3 |
| 14 | [Fine-tuning and LLMOps](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#14-fine-tuning-and-llmops) | 0 of 2 |
| 15 | [System design](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#15-system-design) | 0 of 2 |
| 16 | [Interview preparation](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#16-interview-preparation) | 0 of 1 |
| 17 | [Data structures and algorithms](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#17-data-structures-and-algorithms) | 0 of 6 |

A topic counts as covered when I've solved its exercises myself, not when its notes exist. Data structures and algorithms run alongside the other subjects.

## How it's built

```text
01_python_basics/                      a subject, in the order it should be learned
  README.md                            its topics and sub-topics
  topic_01_fundamentals/               a topic
    01_setup_and_variables.md          a sub-topic: explanation, diagrams, code, mistakes,
    02_numbers_and_strings.md          interview questions with answers, quick revision
    exercises/                         the exercises for the whole topic
      tasks.md                         task, hints and expected result
      ex1.py ... ex4.py, bonus.py
```

## Projects

| # | Project | After | What it is |
|---|---|---|---|
| 1 | Ask your documents | [Retrieval-augmented generation](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#7-retrieval-augmented-generation) | A RAG application over real documents: hybrid search, sources and a refusal when nothing fits. It gets an evaluation dashboard in subject 8, and login with document rights in subject 10 |
| 2 | Data analyst agent | [Agents and MCP](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/README.md#9-agents-and-mcp) | An agent that turns a question into SQL, runs it with read-only rights, draws a chart and writes a summary, with a person approving risky steps |
| 3 | In production on AWS | [AWS for AI engineering](https://github.com/bharadwajnadiminti/ai-journey/blob/full-notes/12_aws/README.md) | One of the two projects packaged, deployed, monitored and secured on AWS, with evals running before every release |

## Running the code

Python 3.13. Create one environment for the whole repo:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
```

Run an exercise from inside its own `exercises` folder, so that imports and data files are found:

```powershell
cd 01_python_basics\topic_01_fundamentals\exercises
python ex1.py
```
