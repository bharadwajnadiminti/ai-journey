# Topic 5 - Exercise 2: Your first uv project

This is your answer file. It's empty on purpose: read the [task, the hints and the expected result](tasks.md#exercise-2-your-first-uv-project), do the work, and write what you did and found out below.

```text
Do this OUTSIDE the repo, in a folder of your own.

1. Create a project with:  uv init token-report
2. Add httpx as a normal package, and pytest as a development package.
3. Look at pyproject.toml and uv.lock. What's the difference between the two?
4. Write main.py: it reads a text from the command line and prints the number of words and an
   estimate of the tokens (words * 1.3, rounded up).
5. Start it with:  uv run main.py "How many days of leave do I get?"
6. Delete the .venv folder completely. Run step 5 again. What happens?
7. Create a .gitignore that contains .venv and .env.

In this file, write down the commands you used, and answer in your own words:
  a. Which files belong in Git, and which don't?
  b. Why does uv.lock belong in Git, although nobody writes it by hand?
  c. What would you tell a colleague who installed a package with plain "pip install"?
```

## My notes
