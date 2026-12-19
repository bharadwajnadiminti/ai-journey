# ai-journey

My hands-on log of moving from data analytics into AI engineering.
Each folder is one lesson: short exercises, written by hand, reviewed and then cleaned up.

## What's here

| Folder | Topics |
|---|---|
| `lesson01/` | Python setup, variables, data types, f-strings for building prompts, numbers, lists |
| `lesson02/` | if/elif/else, for and while loops, dicts, tuples and sets |
| `lesson03/` | Functions, arguments, scope, modules |

Most exercises are small pieces of real LLM work: token cost estimates, prompt builders,
model routing rules, a tiny eval harness, chat message history.

## Roadmap

- [x] Python basics
- [ ] Python: OOP, decorators, generators, async, testing with pytest
- [ ] Git, FastAPI, auth (JWT, OAuth2, RBAC), Docker
- [ ] LLM APIs, RAG, evals
- [ ] Agents, MCP, observability
- [ ] AWS deployment, system design
- [ ] DSA alongside everything (NeetCode 150)

## Running the code

Python 3.13.

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python lesson01\ex2.py
```

For `lesson03`, run the files from inside that folder so the imports work.
