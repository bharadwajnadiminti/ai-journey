# ai-journey

My way from data analytics into AI engineering: notes, exercises and projects, from the first line of Python to agents in production.

This branch, `learning`, holds what I've finished and the topic I'm working on now. When a topic is finished, the next one moves in here. The [`main`](https://github.com/bharadwajnadiminti/ai-journey/tree/main) branch has the complete notes for all 17 subjects.

**Contents:** [Now](#now) · [Covered](#covered) · [Progress](#progress) · [How it's built](#how-its-built) · [Projects](#projects) · [Running the code](#running-the-code)

## Now

**[Python basics](01_python_basics/README.md), Topic 1: Fundamentals**

- [1. Setup and variables](01_python_basics/topic_01_fundamentals/01_setup_and_variables.md): How Python runs a file, virtual environment, variables, basic types, input and output
- [2. Numbers and strings](01_python_basics/topic_01_fundamentals/02_numbers_and_strings.md): Calculating, rounding, token costs, strings, slicing, f-strings, building prompts
- [3. Lists and copies](01_python_basics/topic_01_fundamentals/03_lists_and_copies.md): Indexing, slices, sorting, `==` and `is`, shallow and deep copies
- [4. Conditions and loops](01_python_basics/topic_01_fundamentals/04_conditions_and_loops.md): if/elif/else, `match`, for and while, break and continue, nested loops
- [5. Dicts, tuples and sets](01_python_basics/topic_01_fundamentals/05_dicts_tuples_sets.md): Looking things up, nested dicts, counting and grouping, tuples, sets
- [Exercises](01_python_basics/topic_01_fundamentals/exercises/tasks.md)

**After that:** [Functions and modules](https://github.com/bharadwajnadiminti/ai-journey/blob/main/01_python_basics/README.md#topic-2-functions-and-modules) (Python basics)

## Covered

Nothing yet. I'm working on the first topic.

## Progress

| # | Subject | Topics covered |
|---|---|---|
| 1 | [Python basics](01_python_basics/README.md) | 0 of 5 |
| 2 | [Git and the command line](https://github.com/bharadwajnadiminti/ai-journey/blob/main/02_git_and_command_line/README.md) | 0 of 3 |
| 3 | [Professional Python](https://github.com/bharadwajnadiminti/ai-journey/blob/main/03_professional_python/README.md) | 0 of 5 |
| 4 | [SQL and databases](https://github.com/bharadwajnadiminti/ai-journey/blob/main/04_sql_and_data/README.md) | 0 of 3 |
| 5 | [APIs with FastAPI](https://github.com/bharadwajnadiminti/ai-journey/blob/main/05_fastapi/README.md) | 0 of 3 |
| 6 | [LLM engineering](https://github.com/bharadwajnadiminti/ai-journey/blob/main/06_llm_engineering/README.md) | 0 of 3 |
| 7 | [Retrieval-augmented generation](https://github.com/bharadwajnadiminti/ai-journey/blob/main/07_rag/README.md) | 0 of 3 |
| 8 | [Evals and observability](https://github.com/bharadwajnadiminti/ai-journey/blob/main/08_evals_and_observability/README.md) | 0 of 3 |
| 9 | [Agents and MCP](https://github.com/bharadwajnadiminti/ai-journey/blob/main/09_agents_and_mcp/README.md) | 0 of 3 |
| 10 | [Authentication, authorisation and AI security](https://github.com/bharadwajnadiminti/ai-journey/blob/main/10_auth_and_ai_security/README.md) | 0 of 3 |
| 11 | [Docker and CI/CD](https://github.com/bharadwajnadiminti/ai-journey/blob/main/11_docker_and_cicd/README.md) | 0 of 2 |
| 12 | [AWS for AI engineering](https://github.com/bharadwajnadiminti/ai-journey/blob/main/12_aws/README.md) | 0 of 9 |
| 13 | [Machine learning and deep learning](https://github.com/bharadwajnadiminti/ai-journey/blob/main/13_ml_and_deep_learning/README.md) | 0 of 3 |
| 14 | [Fine-tuning and LLMOps](https://github.com/bharadwajnadiminti/ai-journey/blob/main/14_fine_tuning_and_llmops/README.md) | 0 of 2 |
| 15 | [System design](https://github.com/bharadwajnadiminti/ai-journey/blob/main/15_system_design/README.md) | 0 of 2 |
| 16 | [Interview preparation](https://github.com/bharadwajnadiminti/ai-journey/blob/main/16_interview_preparation/README.md) | 0 of 1 |
| 17 | [Data structures and algorithms](https://github.com/bharadwajnadiminti/ai-journey/blob/main/17_dsa/README.md) | 0 of 6 |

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
      ex1.py ... ex4.py, bonus.py      you write your answers here
      check.py                         tests them, for the Python and DSA topics
```

## Projects

| # | Project | After | What it is |
|---|---|---|---|
| 1 | Ask your documents | [Retrieval-augmented generation](https://github.com/bharadwajnadiminti/ai-journey/blob/main/07_rag/README.md) | A RAG application over real documents: hybrid search, sources and a refusal when nothing fits. It gets an evaluation dashboard in subject 8, and login with document rights in subject 10 |
| 2 | Data analyst agent | [Agents and MCP](https://github.com/bharadwajnadiminti/ai-journey/blob/main/09_agents_and_mcp/README.md) | An agent that turns a question into SQL, runs it with read-only rights, draws a chart and writes a summary, with a person approving risky steps |
| 3 | In production on AWS | [AWS for AI engineering](https://github.com/bharadwajnadiminti/ai-journey/blob/main/12_aws/README.md) | One of the two projects packaged, deployed, monitored and secured on AWS, with evals running before every release |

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
