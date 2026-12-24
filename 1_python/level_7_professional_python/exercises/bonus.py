# Topic 7 - Bonus: A real project with uv (everything together)
#
# This one isn't a single file but a small project of its own. Create it OUTSIDE this repo,
# next to it, and put it on GitHub later if you like it.
#
# Goal: a command line tool that answers questions from text files.
#
#     uv run ask-docs "How many days of leave do I get?"
#     Employees get 24 days of paid leave per year.   (hr_policy.txt)
#
# 1. uv init ask-docs, then add httpx, pydantic and pydantic-settings, and pytest for development.
# 2. src/ask_docs/ contains:
#      settings.py    Settings with pydantic-settings: docs_folder, model_url, api_key (SecretStr)
#      search.py      reads the .txt files, cuts them into sentences, and finds the best one by
#                     counting common words. No model needed for this!
#      model.py       two classes with generate(prompt): HttpModel, built on httpx with timeout and
#                     retry, and FakeModel for the tests. make_model(settings) chooses one of them.
#      answering.py   answer(question, search, model): "I don't know." if nothing was found
#      __init__.py    main(): reads the question from sys.argv, sets up logging, prints the answer
# 3. tests/ contains at least 8 tests. None of them needs the internet or a key.
# 4. If no api_key is set, the tool prints the sentence it found without asking a model.
# 5. README.md explains in 10 lines how somebody can run it.
# 6. No function is longer than about 25 lines, and uv run ruff check finds nothing.
#
# You're done when this works in a freshly cloned folder:
#     uv sync
#     uv run pytest -q
#     uv run ask-docs "How long is the notice period?"
#
# Below, write down what gave you the most trouble. You'll need the answer in an interview.

