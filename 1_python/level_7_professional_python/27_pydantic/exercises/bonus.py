# Topic 27 - Bonus: Tools described by Pydantic
#
# What to do:
#   1. Write a decorator tool(arguments_model) that registers a function together with its Pydantic model for the arguments.
#   2. describe() returns name, docstring and JSON schema for every tool.
#   3. run(name, arguments_json) checks the arguments and calls the function. Every error comes back as a text that starts with "Error:", so that a model can correct itself.
#   4. Register two tools, and show a right call, wrong arguments, broken JSON and an unknown tool.
#   5. Write an agent loop with a fake model that first sends wrong arguments, then right ones, and then the final answer.
#
# Hints:
#   - function(**model.model_dump()) passes the checked values on.
#
# You're done when:
#   - The loop ends with the final answer, and the error message was part of the history.

# Write your code below
