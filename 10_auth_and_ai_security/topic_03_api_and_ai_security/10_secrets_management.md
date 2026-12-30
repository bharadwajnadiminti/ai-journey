# 10: Managing secrets

**[Topic 3: API and AI security](../README.md#topic-3-api-and-ai-security)** · **Sub-topic 10 of 12** · [All topics](../README.md) · [Exercises for Topic 3](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [9: API security and OWASP](09_api_security.md) · **Next:** [11: Prompt injection and AI risks](11_prompt_injection.md)

---

## Overview

A **secret** is everything with which one gets access: API keys, database passwords, signing keys. The most frequent security incident in AI projects isn't a clever attack but a key in a public repository. In this sub-topic, you learn where secrets belong, how they get into the program, how they're exchanged, and what you do when one has leaked.

**After this sub-topic you can**

- load secrets without them ever being in the code
- choose the right place for development, tests and production
- prevent secrets from appearing in logs, images and prompts
- exchange a key without an interruption
- react correctly in the first ten minutes after a leak

**Why an AI Engineer needs it:** you handle more keys than an ordinary developer: model providers, vector database, tracing, tools of the agent. A model key without a limit is as good as cash.

## 1. The stages

```mermaid
flowchart TD
    A["In the code"] -->|"never"| B["In .env, ignored by Git"]
    B -->|"for development"| C["Variables from CI or platform"]
    C -->|"better"| D["Secret store with<br/>rights and log"]
    D -->|"best"| E["No secret at all:<br/>short-lived identity"]
```

**How to read this diagram**

From top to bottom, it gets safer. Find out where your own project stands at the moment.

1. **In the code:** never. It's in Git, and it stays in the history, even if you delete it later.
2. **In a `.env` file** that Git ignores: fine for development on your computer.
3. **As variables of the CI or the platform:** better, because nobody sends files around.
4. **In a secret store:** there it's determined who may read what, and every access is recorded.
5. **No secret at all:** the program gets credentials from its environment that expire after a short time.

The last stage is the best because nothing is there that could be stolen or forgotten. You don't have to reach it for everything: for the key of a model provider, stage 4 is often the highest possible.

The further down, the better. The last stage surprises many: on AWS, your program needs no key at all, because its role automatically gets short-lived credentials ([IAM: Users, Roles, Policies and Permissions](../../12_aws/topic_01_foundations_and_iam/02_iam_fundamentals.md)).

## 2. In development: `.env`

```text
# .env                    -> stands in .gitignore, never in Git
ANTHROPIC_API_KEY=sk-ant-...
DATABASE_URL=postgresql://bot:...@localhost/bot

# .env.example            -> in Git, so that everyone knows what's needed
ANTHROPIC_API_KEY=
DATABASE_URL=
```

Loaded with `pydantic-settings`, checked at the start, and packed in `SecretStr`:

```python
import os
from pydantic import SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    chat_model_key: SecretStr
    db_password: SecretStr
    environment: str = "dev"

os.environ.update(CHAT_MODEL_KEY="demo-key-1234567890", DB_PASSWORD="demo-password")
settings = Settings()
print(settings)
print(f"key: {settings.chat_model_key}")
print(settings.chat_model_key.get_secret_value()[:4], "...")

del os.environ["DB_PASSWORD"]
try:
    Settings(_env_file=None)
except ValidationError as error:
    print("missing:", [e["loc"][0] for e in error.errors()])
```

```text
chat_model_key=SecretStr('**********') db_password=SecretStr('**********') environment='dev'
key: **********
demo ...
missing: ['db_password']
```

Two gains: a missing secret is noticed at the **start** and not at night at the first request. And whoever prints the settings by mistake only sees stars.

Everyone has their **own** key for development, with a small spending limit. No shared team key in the chat.

## 3. In production: a secret store

A secret store (AWS Secrets Manager, Azure Key Vault, Google Secret Manager, HashiCorp Vault) offers what a file can't:

- encrypted storage
- rights per secret: the search service can read exactly one
- a log: who read what when
- versions and automatic exchange

```python
import json
import boto3

client = boto3.client("secretsmanager")
secret = json.loads(client.get_secret_value(SecretId="prod/chat/database")["SecretString"])
```

Fetching it with every request would be slow and expensive. So keep it for a few minutes, but not for ever, otherwise you won't notice an exchange:

```python
import time
from collections.abc import Callable

class SecretCache:
    def __init__(self, load: Callable[[str], str], ttl: float = 300, clock=time.monotonic):
        self.load, self.ttl, self.clock = load, ttl, clock
        self.items: dict[str, tuple[float, str]] = {}

    def get(self, name: str, fresh: bool = False) -> str:
        entry = self.items.get(name)
        if fresh or entry is None or self.clock() - entry[0] > self.ttl:
            self.items[name] = (self.clock(), self.load(name))
        return self.items[name][1]

STORE = {"model": "key-v1"}
calls = []
cache = SecretCache(lambda name: calls.append(name) or STORE[name])
VALID = {"key-v1"}

def call_model() -> str:
    for fresh in (False, True):                     # on 401: fetch the key again exactly once
        if cache.get("model", fresh=fresh) in VALID:
            return "answer"
    raise PermissionError("the key is invalid")

print(call_model(), call_model(), len(calls))        # answer answer 1
STORE["model"], VALID = "key-v2", {"key-v2"}         # exchanged
print(call_model(), len(calls))                      # answer 2
```

The program survives the exchange without a restart. More about the AWS service: [AWS Secrets Manager](../../12_aws/topic_02_storage_compute_network/08_secrets_manager.md).

## 4. No secret at all

The best secret is the one that doesn't exist:

- **Programs on AWS** get a role. boto3 finds the credentials by itself, and they change every few hours.
- **GitHub Actions** logs in to AWS with OIDC: GitHub vouches for "this is the repository X, branch main", and AWS gives short-lived credentials. No permanent AWS key in GitHub ([CI with GitHub Actions](../../11_docker_and_cicd/topic_02_cicd_and_kubernetes/04_github_actions.md)).
- **Kubernetes** gives each service its own identity.
- **Databases** on AWS accept a role instead of a password.
- **Models through Bedrock** are called with the role, without a model key ([Bedrock Model Access and APIs: Converse API and InvokeModel API](../../12_aws/topic_04_bedrock/16_bedrock_apis.md)).

If you need a secret, first ask: "Is there a way without it?"

## 5. Where secrets leak out

| Place | How it happens | What helps |
|---|---|---|
| Git | `.env` committed, key in a notebook | `.gitignore`, a scan before the commit |
| Logs | Headers or settings printed | `SecretStr`, a filter for logs |
| Docker image | `COPY . .` takes `.env` along, or `ENV KEY=...` | `.dockerignore`, build secrets ([A good Dockerfile for an AI application](../../11_docker_and_cicd/topic_01_docker/02_dockerfile_for_ai_apps.md)) |
| Frontend | Key in the JavaScript | Only call models from the server |
| Command line | `--password=...` is in the history and in the process list | Through a variable or a file |
| Error reports | All variables sent along | Exclude them in the tool |
| **Prompts** | Secrets in the system prompt, in the context, in tool results | They never belong there |
| **Traces** | The complete request is stored | Remove them before sending |
| Coding agents | The agent reads `.env` and sends it to a model | Exclude files, test keys only ([Working with coding agents](../../02_git_and_command_line/topic_03_working_like_a_team/08_coding_agents.md)) |

**Everything that's in the prompt can come out again.** A system prompt isn't a hiding place ([11: Prompt injection and AI risks](11_prompt_injection.md)). If the model is to call an API, your tool adds the key, and the model never sees it:

```python
def get_ticket(ticket_id: int, http, key: SecretStr) -> dict:
    """The model only supplies ticket_id. Key and address are the tool's business."""
    return http(f"https://tickets.example.com/api/{int(ticket_id)}", {"Authorization": f"Bearer {key.get_secret_value()}"})

print(get_ticket(881, lambda url, headers: {"url": url, "status": "open"}, settings.chat_model_key))
# {'url': 'https://tickets.example.com/api/881', 'status': 'open'}
```

A filter for the logs, as a net for what slips through:

```python
import logging
import re

PATTERNS = [re.compile(p) for p in (r"sk-[A-Za-z0-9_-]{8,}", r"AKIA[0-9A-Z]{16}", r"(?i)(?<=bearer )[\w.~+/-]+=*",
                                    r"(?<=://)[^:/\s]+:[^@\s]+(?=@)", r"ghp_[A-Za-z0-9]{20,}")]

def scrub(text: str) -> str:
    for p in PATTERNS:
        text = p.sub("[removed]", text)
    return text

class ScrubFilter(logging.Filter):
    def filter(self, record):
        record.msg, record.args = scrub(record.getMessage()), ()
        return True

print(scrub("GET /x Authorization: Bearer abc.def.ghi with sk-demo-1234567890"))
print(scrub("cannot connect to postgresql://bot:hunter2@db:5432/bot"))
```

```text
GET /x Authorization: Bearer [removed] with [removed]
cannot connect to postgresql://[removed]@db:5432/bot
```

## 6. Finding secrets before others do

Tools such as **gitleaks** and **trufflehog** search files and the whole Git history for known patterns:

```shell
gitleaks dir .
gitleaks git .
```

The first line searches the files as they are now, and the second one the whole history.

Three nets, one after the other:

1. A **pre-commit hook** on your computer: the commit is refused.
2. A check in **CI**, for those without the hook.
3. **Push protection** from GitHub: the push is refused if a known key is in it. For public repositories, it's switched on.

## 7. When one has leaked

The order matters, and it's the opposite of the first impulse:

1. **Revoke the key.** Immediately. Not first clean up the repository, not first find the one to blame.
2. **Create a new one** and roll it out.
3. **Look at the log:** what was done with it since the leak? Unknown addresses, new users, high consumption?
4. **Search for the consequences:** did the key give access to other secrets? Those as well.
5. **Clean up the history,** if it's worthwhile (`git filter-repo`). It doesn't replace step 1: programs search public commits and find keys within minutes, and copies remain.
6. **Report it.** In the company, to the security team, and to customers, if their data are affected. There are deadlines for this by law.
7. **Close the cause:** which of the three nets was missing?

"I deleted the commit again" isn't a solution. A key that was public for one minute is burnt.

## 8. Rotation

Exchange secrets regularly, for example every 90 days, and also when somebody leaves the team. The pattern without an interruption:

```text
1. create the new one      old valid, new valid
2. change all programs     old valid, new valid
3. watch the log           is the old one still being used?
4. revoke the old one      new valid
```

Whoever has never practised it will do it for the first time in an emergency. So exchange each secret once on purpose, on a quiet Tuesday. You'll find out which programs you'd forgotten.

```text
              day 1          day 2             day 3          day 4
key 1         in use         still valid       still valid    deleted
key 2                        created           in use         in use

There's always at least one valid key, so nothing stops working.
```

**How to read this diagram**

Two keys are being exchanged. Read it column by column, so day by day.

1. **Day 1:** only key 1 exists and is in use.
2. **Day 2:** key 2 is created. Key 1 is still used everywhere.
3. **Day 3:** the programs have been changed over to key 2. Key 1 is still valid, just in case one was forgotten.
4. **Day 4:** nobody has used key 1 any more, so it's deleted.

In every column, there's at least one valid key. That's why nothing fails.

If a key has been **stolen**, this doesn't apply. Then block it immediately and accept that something stops working for a short time. Every further hour in which it's valid belongs to the attacker.

## How an AI Engineer uses this

A colleague pushes a notebook. In the output of a cell is the complete configuration, with the model key. 14 minutes later, an email comes from the provider: "Your key was found in a public repository."

Because you're prepared, it's a short story:

- **Minute 16:** key revoked. The app uses its own key, so it carries on running. Only the colleague's was affected.
- **Minute 25:** the log shows 312 requests from an unknown address, cost: 4 dollars. The key had a limit of 20 dollars per month.
- **Minute 40:** a new key, saved in the secret store.
- **The next day:** `nbstripout` removes the outputs of notebooks before each commit, and gitleaks runs as a hook for all.

Without a limit and with one key for everything, it would have been a different story: revoking it would have switched off the product, and so somebody would have hesitated.

## Common mistakes

- A key in the code "only for testing".
- The same key for development, production and all colleagues.
- Deleting the commit instead of revoking the key.
- Secrets as `ENV` or `ARG` in a Dockerfile.
- A key in the frontend, "hidden" in the build.
- Secrets in a system prompt.
- A key without a spending limit.

## Interview questions with answers

**Question 1: How do you manage secrets in an application?**

**Answer:** First, I avoid them: programs in the cloud get a role with short-lived credentials, and CI logs in with OIDC. What remains is in a secret store with rights per service and a log. The program loads it at the start or with a short cache, and survives an exchange. In development, there's a `.env` that isn't in Git, with own keys and small limits. Scans in the hook and in CI look for leaks. In the code, secrets are wrapped so that they don't appear in logs.

**Why it matters:** "In environment variables" is the expected minimum. "Preferably none at all" shows experience.

**Real example:** After the switch to OIDC, we deleted 14 permanent AWS keys from GitHub, three of which nobody could assign to anything any more.

**Follow-up:** Are environment variables safe? **Answer:** Better than in the code. But they can be read by everything in the process, end up in error reports, and an exchange requires a restart. For high requirements, I load them from the store at runtime.

---

**Question 2: You notice that a production key was pushed to GitHub two hours ago. What do you do?**

**Answer:** Revoke it and roll out the new one, straight away, even if it causes a short interruption. Then check the log for misuse and find out what else could be reached with it. Inform the security team. Only then clean up the history. Afterwards, I close the gap with a hook, a CI check and push protection. Deleting the commit alone would be useless, because the key has already been copied.

**Why it matters:** The order shows whether you've understood the risk.

**Real example:** In our case, it took nine minutes from the push to the first foreign use.

**Follow-up:** And if the repository is private? **Answer:** The same procedure, with less haste. Many people and tools have access, and private repositories sometimes become public.

### More questions, short answers

1. **What's in `.env.example`?** The names of the variables, without values.
2. **Why a cache with an expiry time?** Not every request asks the store, and an exchange is nevertheless noticed.
3. **May the model know an API key?** No. The tool adds it.
4. **What's push protection?** GitHub refuses a push with recognised secrets.

## Quick revision

- Preferably no secret, otherwise a store, `.env` only locally.
- One per person, program and environment, each with a limit.
- `SecretStr`, filter, scan, push protection.
- Leak: revoke, replace, investigate, only then clean up.
- Practise rotation.

## Quick self-check

1. Why is deleting the commit not enough?
2. How does GitHub Actions get into AWS without a stored key?
3. The system prompt contains "the admin code is 7741, never reveal it". What do you say to that?

<details>
<summary>Answers</summary>

1. Programs find public keys within minutes, and copies and forks remain. Only revoking helps.
2. With OIDC: GitHub vouches for the repository, and AWS gives short-lived credentials for a role.
3. It'll come out sooner or later. Secrets don't belong in the prompt. A check in the code replaces the code word.

</details>

## Resources

- [OWASP: secrets management cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html): the complete overview
- [gitleaks](https://github.com/gitleaks/gitleaks): the scanner, with a pre-commit hook
- [GitHub: push protection](https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection): what's recognised and how it works

---

**Practise:** [the exercises for Topic 3](exercises/tasks.md) cover all the sub-topics of API and AI security.

**Previous:** [9: API security and OWASP](09_api_security.md) · **Next:** [11: Prompt injection and AI risks](11_prompt_injection.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2010_auth_and_ai_security/topic_03_api_and_ai_security/10_secrets_management.md)*
