# Python basics

**Subject 1 of 17** · [All subjects](../README.md)

Every later subject is written in Python, so this comes first.

## Topics

| Topic | Sub-topics | Exercises |
|---|---|---|
| [1. Fundamentals](#topic-1-fundamentals) | 1 to 5 | [10 exercises](topic_01_fundamentals/exercises/tasks.md) |
| [2. Functions and modules](#topic-2-functions-and-modules) | 6 to 8 | [5 exercises](topic_02_functions_and_modules/exercises/tasks.md) |
| [3. Data and errors](#topic-3-data-and-errors) | 9 to 12 | [5 exercises](topic_03_data_and_errors/exercises/tasks.md) |
| [4. Object-oriented programming](#topic-4-object-oriented-programming) | 13 to 17 | [5 exercises](topic_04_oop/exercises/tasks.md) |
| [5. Environments and debugging](#topic-5-environments-and-debugging) | 18 to 19 | [5 exercises](topic_05_environments_and_debugging/exercises/tasks.md) |

## Topic 1: Fundamentals

| Sub-topic | What's inside | First round |
|---|---|---|
| [1. Setup and variables](topic_01_fundamentals/01_setup_and_variables.md) | How Python runs a file, virtual environment, variables, basic types, input and output | core |
| [2. Numbers and strings](topic_01_fundamentals/02_numbers_and_strings.md) | Calculating, rounding, token costs, strings, slicing, f-strings, building prompts | core |
| [3. Lists and copies](topic_01_fundamentals/03_lists_and_copies.md) | Indexing, slices, sorting, `==` and `is`, shallow and deep copies | core |
| [4. Conditions and loops](topic_01_fundamentals/04_conditions_and_loops.md) | if/elif/else, `match`, for and while, break and continue, nested loops | core |
| [5. Dicts, tuples and sets](topic_01_fundamentals/05_dicts_tuples_sets.md) | Looking things up, nested dicts, counting and grouping, tuples, sets | core |

**Exercises:** [tasks for Fundamentals](topic_01_fundamentals/exercises/tasks.md)

## Topic 2: Functions and modules

| Sub-topic | What's inside | First round |
|---|---|---|
| [6. Functions and arguments](topic_02_functions_and_modules/06_functions_and_arguments.md) | return, default values, `*args` and `**kwargs`, the trap with a list as default value | core |
| [7. Scope, lambda and functions as values](topic_02_functions_and_modules/07_scope_and_lambda.md) | Where Python looks for a name, `nonlocal`, lambda, passing functions, agent tools | later |
| [8. Modules and packages](topic_02_functions_and_modules/08_modules_and_packages.md) | Imports, packages, `__name__`, fixing import errors | core |

**Exercises:** [tasks for Functions and modules](topic_02_functions_and_modules/exercises/tasks.md)

## Topic 3: Data and errors

| Sub-topic | What's inside | First round |
|---|---|---|
| [9. Comprehensions](topic_03_data_and_errors/09_comprehensions.md) | List, dict and set comprehensions, filtering, generator expressions | core |
| [10. Exceptions](topic_03_data_and_errors/10_exceptions.md) | Reading a traceback, try/except/else/finally, raise, assert, `math.isclose` | core |
| [11. Files and paths](topic_03_data_and_errors/11_files_and_paths.md) | Opening files safely, encodings, pathlib, walking through folders | core |
| [12. JSON and JSONL](topic_03_data_and_errors/12_json_and_jsonl.md) | dumps and loads, broken JSON from a model, JSON Lines | core |

**Exercises:** [tasks for Data and errors](topic_03_data_and_errors/exercises/tasks.md)

## Topic 4: Object-oriented programming

| Sub-topic | What's inside | First round |
|---|---|---|
| [13. Classes and objects](topic_04_oop/13_classes_and_objects.md) | `self`, `__init__`, methods, class and instance attributes, properties | core |
| [14. Dataclasses](topic_04_oop/14_dataclasses.md) | `field(default_factory=...)`, `__post_init__`, frozen, converting to JSON | core |
| [15. Inheritance and composition](topic_04_oop/15_inheritance_and_composition.md) | `super()`, polymorphism, abstract base classes, "has a" or "is a" | later |
| [16. Dunder methods](topic_04_oop/16_dunder_methods.md) | `__len__`, `__getitem__`, `__call__`, `__eq__` and `__hash__`, `__enter__`, `__new__` | later |
| [17. Class methods, static methods and the MRO](topic_04_oop/17_class_static_methods_mro.md) | `@classmethod`, `@staticmethod`, the diamond, what `super()` really does | later |

**Exercises:** [tasks for Object-oriented programming](topic_04_oop/exercises/tasks.md)

## Topic 5: Environments and debugging

| Sub-topic | What's inside | First round |
|---|---|---|
| [18. Environments, uv and logging](topic_05_environments_and_debugging/18_environments_uv_logging.md) | venv, uv, pyproject.toml, secrets, structured logs | core |
| [19. Debugging](topic_05_environments_and_debugging/19_debugging.md) | Tracebacks, breakpoint, VS Code debugger, a method for difficult bugs | core |

**Exercises:** [tasks for Environments and debugging](topic_05_environments_and_debugging/exercises/tasks.md)
