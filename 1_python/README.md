# Python

Python for AI engineering in 37 topics across 9 levels, from the first variable to a small evaluation tool and interview questions.

## How a topic is built

```text
level_1_fundamentals/
  02_numbers_and_strings/
    notes.md          the topic: sub-topics, diagrams, common mistakes, interview questions with answers, resources
    images/           pictures used in the notes (only where a topic needs them)
    exercises/
      tasks.md        what to build, with hints and what "done" means
      ex1.py ... ex4.py
      bonus.py
```

1. Read `notes.md` and type the examples yourself.
2. Open `exercises/tasks.md` and write the code in the exercise files.
3. After the review, the finished solution goes into the same file and the count below goes up.

The numbers run through all levels, so the order is always 01 to 37.

## Topics

**Done** means: studied, and the exercises of that part were reviewed. These topics also got a few extra exercises that are still open, which is why the count can be lower than 5.

### Level 1: Fundamentals

| Topic | What's inside | Exercises solved | Status |
|---|---|---|---|
| [01 Setup and variables](level_1_fundamentals/01_setup_and_variables/notes.md) | How Python runs a file, virtual environment, variables, basic types, input and output | [1 of 5](level_1_fundamentals/01_setup_and_variables/exercises/tasks.md) | Done |
| [02 Numbers and strings](level_1_fundamentals/02_numbers_and_strings/notes.md) | Calculating, rounding, token costs, strings, slicing, f-strings, building prompts | [3 of 5](level_1_fundamentals/02_numbers_and_strings/exercises/tasks.md) | Done |
| [03 Lists and copies](level_1_fundamentals/03_lists_and_copies/notes.md) | Indexing, slices, sorting, `==` and `is`, shallow and deep copies | [1 of 5](level_1_fundamentals/03_lists_and_copies/exercises/tasks.md) | Done |
| [04 Conditions and loops](level_1_fundamentals/04_conditions_and_loops/notes.md) | if/elif/else, `match`, for and while, break and continue, nested loops | [3 of 5](level_1_fundamentals/04_conditions_and_loops/exercises/tasks.md) | Done |
| [05 Dicts, tuples and sets](level_1_fundamentals/05_dicts_tuples_sets/notes.md) | Looking things up, nested dicts, counting and grouping, tuples, sets | [2 of 5](level_1_fundamentals/05_dicts_tuples_sets/exercises/tasks.md) | Done |

### Level 2: Functions and modules

| Topic | What's inside | Exercises solved | Status |
|---|---|---|---|
| [06 Functions and arguments](level_2_functions_and_modules/06_functions_and_arguments/notes.md) | return, default values, `*args` and `**kwargs`, the trap with a list as default value | [4 of 5](level_2_functions_and_modules/06_functions_and_arguments/exercises/tasks.md) | Done |
| [07 Scope, lambda and functions as values](level_2_functions_and_modules/07_scope_and_lambda/notes.md) | Where Python looks for a name, `nonlocal`, lambda, passing functions, agent tools | [0 of 5](level_2_functions_and_modules/07_scope_and_lambda/exercises/tasks.md) | Done |
| [08 Modules and packages](level_2_functions_and_modules/08_modules_and_packages/notes.md) | Imports, packages, `__name__`, fixing import errors | [1 of 5](level_2_functions_and_modules/08_modules_and_packages/exercises/tasks.md) | Done |

### Level 3: Data and errors

| Topic | What's inside | Exercises solved | Status |
|---|---|---|---|
| [09 Comprehensions](level_3_data_and_errors/09_comprehensions/notes.md) | List, dict and set comprehensions, filtering, generator expressions | [1 of 5](level_3_data_and_errors/09_comprehensions/exercises/tasks.md) | Done |
| [10 Exceptions](level_3_data_and_errors/10_exceptions/notes.md) | Reading a traceback, try/except/else/finally, raise, assert, `math.isclose` | [1 of 5](level_3_data_and_errors/10_exceptions/exercises/tasks.md) | Done |
| [11 Files and paths](level_3_data_and_errors/11_files_and_paths/notes.md) | Opening files safely, encodings, pathlib, walking through folders | [1 of 5](level_3_data_and_errors/11_files_and_paths/exercises/tasks.md) | Done |
| [12 JSON and JSONL](level_3_data_and_errors/12_json_and_jsonl/notes.md) | dumps and loads, broken JSON from a model, JSON Lines | [2 of 5](level_3_data_and_errors/12_json_and_jsonl/exercises/tasks.md) | Done |

### Level 4: Object-oriented programming

| Topic | What's inside | Exercises solved | Status |
|---|---|---|---|
| [13 Classes and objects](level_4_oop/13_classes_and_objects/notes.md) | `self`, `__init__`, methods, class and instance attributes, properties | [0 of 5](level_4_oop/13_classes_and_objects/exercises/tasks.md) | To do |
| [14 Dataclasses](level_4_oop/14_dataclasses/notes.md) | `field(default_factory=...)`, `__post_init__`, frozen, converting to JSON | [0 of 5](level_4_oop/14_dataclasses/exercises/tasks.md) | To do |
| [15 Inheritance and composition](level_4_oop/15_inheritance_and_composition/notes.md) | `super()`, polymorphism, abstract base classes, "has a" or "is a" | [0 of 5](level_4_oop/15_inheritance_and_composition/exercises/tasks.md) | To do |
| [16 Dunder methods](level_4_oop/16_dunder_methods/notes.md) | `__len__`, `__getitem__`, `__call__`, `__eq__` and `__hash__`, `__enter__`, `__new__` | [0 of 5](level_4_oop/16_dunder_methods/exercises/tasks.md) | To do |
| [17 Class methods, static methods and the MRO](level_4_oop/17_class_static_methods_mro/notes.md) | `@classmethod`, `@staticmethod`, the diamond, what `super()` really does | [0 of 5](level_4_oop/17_class_static_methods_mro/exercises/tasks.md) | To do |

### Level 5: Advanced Python

| Topic | What's inside | Exercises solved | Status |
|---|---|---|---|
| [18 Iterators and generators](level_5_advanced_python/18_iterators_and_generators/notes.md) | `__iter__` and `__next__`, `yield`, pipelines, batches, streaming | [0 of 5](level_5_advanced_python/18_iterators_and_generators/exercises/tasks.md) | To do |
| [19 Decorators](level_5_advanced_python/19_decorators/notes.md) | Closures, `@wraps`, retry, decorators with settings, caching | [0 of 5](level_5_advanced_python/19_decorators/exercises/tasks.md) | To do |
| [20 Context managers](level_5_advanced_python/20_context_managers/notes.md) | `with`, `@contextmanager`, `__enter__` and `__exit__`, cleaning up after errors | [0 of 5](level_5_advanced_python/20_context_managers/exercises/tasks.md) | To do |
| [21 Type hints](level_5_advanced_python/21_type_hints/notes.md) | The hints you need, Protocol, mypy, your own type names | [0 of 5](level_5_advanced_python/21_type_hints/exercises/tasks.md) | To do |

### Level 6: Standard library

| Topic | What's inside | Exercises solved | Status |
|---|---|---|---|
| [22 collections, itertools and functools](level_6_standard_library/22_collections_itertools_functools/notes.md) | Counter, defaultdict, deque, itertools, `lru_cache`, `partial` | [0 of 5](level_6_standard_library/22_collections_itertools_functools/exercises/tasks.md) | To do |
| [23 Regular expressions](level_6_standard_library/23_regular_expressions/notes.md) | Building blocks, groups, greedy matching, removing personal data | [0 of 5](level_6_standard_library/23_regular_expressions/exercises/tasks.md) | To do |
| [24 Dates and time zones](level_6_standard_library/24_dates_and_time_zones/notes.md) | datetime, UTC and local time, formats, measuring duration | [0 of 5](level_6_standard_library/24_dates_and_time_zones/exercises/tasks.md) | To do |

### Level 7: Professional Python

| Topic | What's inside | Exercises solved | Status |
|---|---|---|---|
| [25 Environments, uv and logging](level_7_professional_python/25_environments_uv_logging/notes.md) | venv, uv, pyproject.toml, secrets, structured logs | [0 of 5](level_7_professional_python/25_environments_uv_logging/exercises/tasks.md) | To do |
| [26 Testing with pytest](level_7_professional_python/26_pytest/notes.md) | First tests, fixtures, parametrize, testing code that calls a model | [0 of 5](level_7_professional_python/26_pytest/exercises/tasks.md) | To do |
| [27 Pydantic](level_7_professional_python/27_pydantic/notes.md) | Models, validation rules, structured output, settings | [0 of 5](level_7_professional_python/27_pydantic/exercises/tasks.md) | To do |
| [28 HTTP with httpx](level_7_professional_python/28_http_with_httpx/notes.md) | Requests, timeouts, retries with growing pauses, streaming, status codes | [0 of 5](level_7_professional_python/28_http_with_httpx/exercises/tasks.md) | To do |
| [29 Clean code and design patterns](level_7_professional_python/29_clean_code_and_design_patterns/notes.md) | Project layout, clean functions, Strategy, Factory, Adapter, SOLID | [0 of 5](level_7_professional_python/29_clean_code_and_design_patterns/exercises/tasks.md) | To do |
| [30 Debugging](level_7_professional_python/30_debugging/notes.md) | Tracebacks, breakpoint, VS Code debugger, a method for difficult bugs | [0 of 5](level_7_professional_python/30_debugging/exercises/tasks.md) | To do |

### Level 8: Performance and data

| Topic | What's inside | Exercises solved | Status |
|---|---|---|---|
| [31 async and await](level_8_performance_and_data/31_async/notes.md) | Event loop, gather, Semaphore, time limits, TaskGroup | [0 of 5](level_8_performance_and_data/31_async/exercises/tasks.md) | To do |
| [32 Threads, processes and the GIL](level_8_performance_and_data/32_threads_processes_gil/notes.md) | The GIL, race conditions, locks, queues, choosing the right one | [0 of 5](level_8_performance_and_data/32_threads_processes_gil/exercises/tasks.md) | To do |
| [33 Memory and speed](level_8_performance_and_data/33_memory_and_speed/notes.md) | Reference counting, memory leaks, Big-O, profiling | [0 of 5](level_8_performance_and_data/33_memory_and_speed/exercises/tasks.md) | To do |
| [34 NumPy](level_8_performance_and_data/34_numpy/notes.md) | Shapes, axis, broadcasting, cosine similarity, a small vector search | [0 of 5](level_8_performance_and_data/34_numpy/exercises/tasks.md) | To do |
| [35 Pandas](level_8_performance_and_data/35_pandas/notes.md) | Cleaning, filtering, groupby, merge, percentiles, evaluating logs | [0 of 5](level_8_performance_and_data/35_pandas/exercises/tasks.md) | To do |

### Level 9: Project and interviews

| Topic | What's inside | Exercises solved | Status |
|---|---|---|---|
| [36 Mini project: an evaluation tool](level_9_project_and_interviews/36_mini_project/notes.md) | Compare two models on the same questions and write a report | project | To do |
| [37 Interview preparation](level_9_project_and_interviews/37_interview_prep/notes.md) | Questions with answers, solved coding problems, practice problems | [0 of 5](level_9_project_and_interviews/37_interview_prep/exercises/tasks.md) | To do |

## Running the exercises

Run a file from inside its own `exercises` folder, so that imports and data files are found:

```powershell
cd 1_python\level_1_fundamentals\02_numbers_and_strings\exercises
python ex1.py
```

The later topics need extra packages:

```powershell
pip install httpx numpy pandas pydantic pydantic-settings pytest
```
