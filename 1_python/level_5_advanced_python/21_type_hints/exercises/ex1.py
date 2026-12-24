# Topic 21 - Exercise 1: Type hints and a small tool registry (Callable, Literal, Protocol)
#
# Every function in this file needs type hints for all arguments and the return value.
#
# 1. A registry for tools, as agent frameworks have it:
#      TOOLS: dict[str, Callable[..., str]] = {}
#      @tool                         registers the function under its name, returns it unchanged
#
# 2. describe_tools() -> list[dict[str, object]]
#      For each tool: {"name": ..., "description": <docstring>, "parameters": {"city": "str"}}
#      This is the information a model gets so that it can choose a tool.
#
# 3. run_tool(name, arguments) -> str
#      Runs the tool with **arguments. If there's no such tool, or the arguments don't fit,
#      return a helpful text starting with "Error:" instead of crashing. The model reads this
#      text and can correct itself.
#
# 4. A Protocol called Model with one method:  choose_tool(self, question: str) -> tuple[str, dict]
#    and a class KeywordModel that fits it WITHOUT inheriting from it. It returns
#    ("get_weather", {"city": "Delhi"}) if "weather" is in the question, otherwise
#    ("search_docs", {"query": question}).
#
# 5. answer(model: Model, question: str) -> str   asks the model for a tool and runs it.
#
# Then:
#   1. Register two tools: get_weather(city: str) and search_docs(query: str, limit: int = 3).
#   2. Print describe_tools(), one tool per line.
#   3. Print answer(...) for "How is the weather?" and "How many days of leave?".
#   4. Print run_tool("delete_everything", {}) and run_tool("get_weather", {"town": "Delhi"}).
#   5. Run mypy on this file and fix what it finds:  pip install mypy, then  mypy ex4.py
#
# Hints:
#   - A function's hints are in function.__annotations__, for example
#     {"city": <class 'str'>, "return": <class 'str'>}. Leave out "return".
#   - hint.__name__ gives "str" as text.
#   - Wrong argument names raise a TypeError.

# Write your code below

