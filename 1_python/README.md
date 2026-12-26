# Python

Python for AI engineering in 9 topics with 37 sub-topics, from the first variable to a small evaluation tool and interview questions. It's written for everyone who wants to become an AI engineer, and you don't need any previous knowledge.

## How it's built

```text
1_python/
  level_1_fundamentals/              Topic 1
    01_setup_and_variables.md        a sub-topic: explanation, diagrams, common mistakes,
    02_numbers_and_strings.md        interview questions with answers, quick revision, resources
    ...
    exercises/                       the exercises for the whole topic
      tasks.md                       task, hints and expected result
      ex1.py ... ex4.py
      bonus.py
```

1. Read the sub-topics of a topic in order and type the examples yourself.
2. Open `exercises/tasks.md` and write the code in the exercise files. Together, the exercises practise the whole topic.
3. Where a topic has solutions, they're in the same exercise files. Cover the file, write your own version first, and then compare. The table below shows which topics have them. In the others, the files contain the task and hints, and you write the solution yourself.

The numbers of the sub-topics run through all the topics, so the order is always 01 to 37.

## Overview

| Topic | Sub-topics | Exercises | Solutions |
|---|---|---|---|
| [1. Fundamentals](#topic-1-fundamentals) | 01 to 05 | [10](level_1_fundamentals/exercises/tasks.md) | Included |
| [2. Functions and modules](#topic-2-functions-and-modules) | 06 to 08 | [5](level_2_functions_and_modules/exercises/tasks.md) | Included |
| [3. Data and errors](#topic-3-data-and-errors) | 09 to 12 | [5](level_3_data_and_errors/exercises/tasks.md) | Included |
| [4. Object-oriented programming](#topic-4-object-oriented-programming) | 13 to 17 | [5](level_4_oop/exercises/tasks.md) | Open, solve them yourself |
| [5. Advanced Python](#topic-5-advanced-python) | 18 to 21 | [5](level_5_advanced_python/exercises/tasks.md) | Open, solve them yourself |
| [6. Standard library](#topic-6-standard-library) | 22 to 24 | [5](level_6_standard_library/exercises/tasks.md) | Open, solve them yourself |
| [7. Professional Python](#topic-7-professional-python) | 25 to 30 | [5](level_7_professional_python/exercises/tasks.md) | Open, solve them yourself |
| [8. Performance and data](#topic-8-performance-and-data) | 31 to 35 | [5](level_8_performance_and_data/exercises/tasks.md) | Open, solve them yourself |
| [9. Project and interviews](#topic-9-project-and-interviews) | 36 to 37 | [5](level_9_project_and_interviews/exercises/tasks.md) | Open, solve them yourself |

## Topic 1: Fundamentals

| Sub-topic | What's inside |
|---|---|
| [01 Setup and variables](level_1_fundamentals/01_setup_and_variables.md) | How Python runs a file, virtual environment, variables, basic types, input and output |
| [02 Numbers and strings](level_1_fundamentals/02_numbers_and_strings.md) | Calculating, rounding, token costs, strings, slicing, f-strings, building prompts |
| [03 Lists and copies](level_1_fundamentals/03_lists_and_copies.md) | Indexing, slices, sorting, `==` and `is`, shallow and deep copies |
| [04 Conditions and loops](level_1_fundamentals/04_conditions_and_loops.md) | if/elif/else, `match`, for and while, break and continue, nested loops |
| [05 Dicts, tuples and sets](level_1_fundamentals/05_dicts_tuples_sets.md) | Looking things up, nested dicts, counting and grouping, tuples, sets |

**Exercises:** [tasks for Topic 1](level_1_fundamentals/exercises/tasks.md)

## Topic 2: Functions and modules

| Sub-topic | What's inside |
|---|---|
| [06 Functions and arguments](level_2_functions_and_modules/06_functions_and_arguments.md) | return, default values, `*args` and `**kwargs`, the trap with a list as default value |
| [07 Scope, lambda and functions as values](level_2_functions_and_modules/07_scope_and_lambda.md) | Where Python looks for a name, `nonlocal`, lambda, passing functions, agent tools |
| [08 Modules and packages](level_2_functions_and_modules/08_modules_and_packages.md) | Imports, packages, `__name__`, fixing import errors |

**Exercises:** [tasks for Topic 2](level_2_functions_and_modules/exercises/tasks.md)

## Topic 3: Data and errors

| Sub-topic | What's inside |
|---|---|
| [09 Comprehensions](level_3_data_and_errors/09_comprehensions.md) | List, dict and set comprehensions, filtering, generator expressions |
| [10 Exceptions](level_3_data_and_errors/10_exceptions.md) | Reading a traceback, try/except/else/finally, raise, assert, `math.isclose` |
| [11 Files and paths](level_3_data_and_errors/11_files_and_paths.md) | Opening files safely, encodings, pathlib, walking through folders |
| [12 JSON and JSONL](level_3_data_and_errors/12_json_and_jsonl.md) | dumps and loads, broken JSON from a model, JSON Lines |

**Exercises:** [tasks for Topic 3](level_3_data_and_errors/exercises/tasks.md)

## Topic 4: Object-oriented programming

| Sub-topic | What's inside |
|---|---|
| [13 Classes and objects](level_4_oop/13_classes_and_objects.md) | `self`, `__init__`, methods, class and instance attributes, properties |
| [14 Dataclasses](level_4_oop/14_dataclasses.md) | `field(default_factory=...)`, `__post_init__`, frozen, converting to JSON |
| [15 Inheritance and composition](level_4_oop/15_inheritance_and_composition.md) | `super()`, polymorphism, abstract base classes, "has a" or "is a" |
| [16 Dunder methods](level_4_oop/16_dunder_methods.md) | `__len__`, `__getitem__`, `__call__`, `__eq__` and `__hash__`, `__enter__`, `__new__` |
| [17 Class methods, static methods and the MRO](level_4_oop/17_class_static_methods_mro.md) | `@classmethod`, `@staticmethod`, the diamond, what `super()` really does |

**Exercises:** [tasks for Topic 4](level_4_oop/exercises/tasks.md)

## Topic 5: Advanced Python

| Sub-topic | What's inside |
|---|---|
| [18 Iterators and generators](level_5_advanced_python/18_iterators_and_generators.md) | `__iter__` and `__next__`, `yield`, pipelines, batches, streaming |
| [19 Decorators](level_5_advanced_python/19_decorators.md) | Closures, `@wraps`, retry, decorators with settings, caching |
| [20 Context managers](level_5_advanced_python/20_context_managers.md) | `with`, `@contextmanager`, `__enter__` and `__exit__`, cleaning up after errors |
| [21 Type hints](level_5_advanced_python/21_type_hints.md) | The hints you need, Protocol, mypy, your own type names |

**Exercises:** [tasks for Topic 5](level_5_advanced_python/exercises/tasks.md)

## Topic 6: Standard library

| Sub-topic | What's inside |
|---|---|
| [22 collections, itertools and functools](level_6_standard_library/22_collections_itertools_functools.md) | Counter, defaultdict, deque, itertools, `lru_cache`, `partial` |
| [23 Regular expressions](level_6_standard_library/23_regular_expressions.md) | Building blocks, groups, greedy matching, removing personal data |
| [24 Dates and time zones](level_6_standard_library/24_dates_and_time_zones.md) | datetime, UTC and local time, formats, measuring duration |

**Exercises:** [tasks for Topic 6](level_6_standard_library/exercises/tasks.md)

## Topic 7: Professional Python

| Sub-topic | What's inside |
|---|---|
| [25 Environments, uv and logging](level_7_professional_python/25_environments_uv_logging.md) | venv, uv, pyproject.toml, secrets, structured logs |
| [26 Testing with pytest](level_7_professional_python/26_pytest.md) | First tests, fixtures, parametrize, testing code that calls a model |
| [27 Pydantic](level_7_professional_python/27_pydantic.md) | Models, validation rules, structured output, settings |
| [28 HTTP with httpx](level_7_professional_python/28_http_with_httpx.md) | Requests, timeouts, retries with growing pauses, streaming, status codes |
| [29 Clean code and design patterns](level_7_professional_python/29_clean_code_and_design_patterns.md) | Project layout, clean functions, Strategy, Factory, Adapter, SOLID |
| [30 Debugging](level_7_professional_python/30_debugging.md) | Tracebacks, breakpoint, VS Code debugger, a method for difficult bugs |

**Exercises:** [tasks for Topic 7](level_7_professional_python/exercises/tasks.md)

## Topic 8: Performance and data

| Sub-topic | What's inside |
|---|---|
| [31 async and await](level_8_performance_and_data/31_async.md) | Event loop, gather, Semaphore, time limits, TaskGroup |
| [32 Threads, processes and the GIL](level_8_performance_and_data/32_threads_processes_gil.md) | The GIL, race conditions, locks, queues, choosing the right one |
| [33 Memory and speed](level_8_performance_and_data/33_memory_and_speed.md) | Reference counting, memory leaks, Big-O, profiling |
| [34 NumPy](level_8_performance_and_data/34_numpy.md) | Shapes, axis, broadcasting, cosine similarity, a small vector search |
| [35 Pandas](level_8_performance_and_data/35_pandas.md) | Cleaning, filtering, groupby, merge, percentiles, evaluating logs |

**Exercises:** [tasks for Topic 8](level_8_performance_and_data/exercises/tasks.md)

## Topic 9: Project and interviews

| Sub-topic | What's inside |
|---|---|
| [36 Mini project: an evaluation tool](level_9_project_and_interviews/36_mini_project.md) | Compare two models on the same questions and write a report |
| [37 Interview preparation](level_9_project_and_interviews/37_interview_prep.md) | Questions with answers, solved coding problems, practice problems |

**Exercises:** [tasks for Topic 9](level_9_project_and_interviews/exercises/tasks.md). The [mini project](level_9_project_and_interviews/36_mini_project.md) is the other half of this topic.

## Running the exercises

Run a file from inside its own `exercises` folder, so that imports and data files are found:

```powershell
cd 1_python\level_1_fundamentals\exercises
python ex1.py
```

On macOS and Linux, write the path with `/`: `cd 1_python/level_1_fundamentals/exercises`.

The later topics need extra packages:

```powershell
pip install httpx numpy pandas pydantic pydantic-settings pytest
```
