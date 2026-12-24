# Topic 07 - Exercise 3: A safe tool registry
#
# What to do:
#   1. Write three small tools with docstrings: add(a, b), word_count(text) and today().
#   2. Put them into a dict TOOLS.
#   3. Write run_tool(name, arguments), which never crashes. Unknown tools and wrong arguments give a text that starts with "Error:".
#   4. Write describe_tools(), which returns one line per tool with its name and its docstring.
#   5. Run all the requests below and print the results.
#
# Hints:
#   - function.__doc__ is the docstring.
#   - Wrong arguments raise a TypeError.
#
# You're done when:
#   - Two of the four requests give a result, and two give a text with "Error:".

requests = [
    {"tool": "add", "arguments": {"a": 2, "b": 3}},
    {"tool": "word_count", "arguments": {"text": "RAG adds documents"}},
    {"tool": "delete_everything", "arguments": {}},
    {"tool": "add", "arguments": {"a": 2, "c": 3}},
]

# Write your code below
