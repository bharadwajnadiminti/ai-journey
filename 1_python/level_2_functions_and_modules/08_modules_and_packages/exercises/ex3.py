# Topic 08 - Exercise 3: Build a package
#
# What to do:
#   1. Create a folder ask_app with __init__.py, prompts.py, model.py and main.py.
#   2. model.py contains generate(prompt), which returns "echo: " + the first 30 characters.
#   3. main.py builds a prompt, calls generate and prints the answer. Put this into a function main().
#   4. __init__.py makes generate available, so that "from ask_app import generate" works.
#   5. Start it from this folder with: python -m ask_app.main
#   6. Write the command you used and one import error that you ran into in a comment in ex3.py.
#
# Hints:
#   - Inside the package, import with the full name: from ask_app.prompts import build_prompt
#
# You're done when:
#   - python -m ask_app.main works, and "from ask_app import generate" works in ex3.py.

# Write your code below
