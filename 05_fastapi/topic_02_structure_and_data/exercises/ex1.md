# Topic 2 - Exercise 1: From one file to a project

```text
Create a folder ex1_project with: main, settings, dependencies, errors, api/, services/, adapters/ and tests/.

1. The routes contain no logic: read, call, answer.
2. services/ imports nothing from FastAPI. Prove it with a test that searches the files.
3. Settings with pydantic-settings; the start fails if API_KEY is missing.
4. current_user as a dependency on the router, not on each endpoint.
5. In the lifespan, a fake LLM client is created and closed at the end.
In ex1.md: the tree of folders, one sentence for each file, and what you'd have to change to switch
the provider of the model.
```

## My notes
