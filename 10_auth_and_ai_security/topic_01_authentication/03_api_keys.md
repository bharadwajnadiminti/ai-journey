# 3: API keys

**[Topic 1: Authentication: who are you?](../README.md#topic-1-authentication-who-are-you)** · **Sub-topic 3 of 12** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [2: Passwords, sessions and cookies](02_passwords_sessions_cookies.md) · **Next:** [4: JWT access and refresh tokens](04_jwt.md)

---

## Overview

An **API key** is a long random text that a program sends along with each request. You already use one yourself, for the model provider. In this sub-topic, you change sides: you create keys for the users of **your** API, store them safely, and make sure that a stolen key causes as little damage as possible.

**After this sub-topic you can**

- create keys that can't be guessed and are recognised in a leak
- store them only as a hash and check them quickly
- give them rights, limits and an expiry date
- exchange them without an interruption
- say when a key isn't enough

**Why an AI Engineer needs it:** nearly every AI API works with keys. And a leaked key to a model API costs real money: automatic programs search GitHub for them and use them within minutes.

## 1. What a good key looks like

```python
import hashlib
import secrets
import zlib

def base62(number: int) -> str:
    digits = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    text = ""
    while number:
        number, rest = divmod(number, 62)
        text = digits[rest] + text
    return text or "0"

def checksum(text: str) -> str:
    return base62(zlib.crc32(text.encode())).rjust(6, "0")

def new_key(environment: str = "live") -> tuple[str, str, str]:
    """Returns (complete key, public id, hash of the key)."""
    key_id, secret = secrets.token_hex(4), secrets.token_hex(24)
    body = f"acme_{environment}_{key_id}_{secret}"
    key = body + checksum(body)
    return key, key_id, hashlib.sha256(key.encode()).hexdigest()

key, key_id, digest = new_key()
print(len(key), key.startswith("acme_live_"), key_id in key, len(digest))        # 73 True True 64
```

It consists of parts, and each has a purpose:

```text
acme_live_3f9a1c07_b2c4...e91Tq0ZxK
|    |    |        |          |
|    |    |        |          checksum: typing errors are recognised without the database
|    |    |        the secret: 192 bits of randomness
|    |    public id: for finding and for displaying
|    environment: a test key doesn't work in production
prefix: recognisable for you, for others, and for secret scanners
```

**How to read this diagram**

The upper line is a key. Each line below it explains one part. Read it from left to right.

1. **`acme`:** the prefix shows which company the key belongs to.
2. **`live`:** the environment. A key with `test` doesn't work in production, and the other way round.
3. **`3f9a1c07`:** a public ID. You can show it in lists and logs, and find the key in the database with it.
4. **The long part:** the actual secret, pure chance. Nobody can guess it.
5. **The last characters:** a checksum. If somebody makes a typing mistake while copying, your program notices it without asking the database.

So only one of the five parts is really secret. The others help people and programs to deal with the key safely.

The prefix is more important than it seems. GitHub and other services search uploaded code for known patterns, and can report a leaked key to the provider. This only works if it's recognisable.

## 2. Only the hash is stored

You show the complete key **once**, directly after creating it. After that, not even you have it. The hash is in the database.

Why is the fast SHA-256 enough here, although it's forbidden for passwords ([2: Passwords, sessions and cookies](02_passwords_sessions_cookies.md))? Because the key has 192 bits of real randomness. Nobody can guess that, however fast it is. Passwords are thought up by people, and there are lists of them. And because the check happens with each request, it should be quick.

```python
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
import hmac

@dataclass
class KeyRow:
    key_id: str
    digest: str
    owner: str
    scopes: set[str]
    expires: datetime
    revoked: bool = False
    last_used: datetime | None = None

TABLE: dict[str, KeyRow] = {}

def create(owner: str, scopes: set[str], now: datetime, days: int = 90) -> str:
    key, key_id, digest = new_key()
    TABLE[key_id] = KeyRow(key_id, digest, owner, scopes, now + timedelta(days=days))
    return key

def check(header: str | None, needed: str, now: datetime) -> tuple[int, str]:
    if not header or not header.startswith("Bearer "):
        return 401, "send your key as Authorization: Bearer ..."
    key = header.removeprefix("Bearer ").strip()
    if checksum(key[:-6]) != key[-6:]:
        return 401, "the key is incomplete or contains a typing error"
    row = TABLE.get(key.split("_")[2])
    if row is None or not hmac.compare_digest(row.digest, hashlib.sha256(key.encode()).hexdigest()):
        return 401, "unknown key"
    if row.revoked or row.expires <= now:
        return 401, "the key is no longer valid"
    if needed not in row.scopes:
        return 403, f"the key doesn't have the scope {needed}"
    row.last_used = now
    return 200, row.owner

now = datetime(2026, 12, 28, tzinfo=UTC)
k = create("Globex", {"chat:write"}, now)
print(check(f"Bearer {k}", "chat:write", now))
print(check(f"Bearer {k}", "documents:read", now))
print(check(f"Bearer {k[:-1]}", "chat:write", now))
print(check(f"Bearer {k}", "chat:write", now + timedelta(days=91)))
```

```text
(200, 'Globex')
(403, "the key doesn't have the scope documents:read")
(401, 'the key is incomplete or contains a typing error')
(401, 'the key is no longer valid')
```

With many requests, you keep the result in memory or in Redis for a short time, for example 60 seconds. The price: a blocked key still works for up to 60 seconds.

The key goes into the header, **never into the address**: `?api_key=...` ends up in the logs of every server on the way, and in the browser's history.

```mermaid
flowchart LR
    A["create a key"] --> B["show it once<br/>to the owner"]
    A --> C[("database:<br/>prefix and hash")]
    D["request with a key"] --> E["calculate its hash"] --> F{"is this hash<br/>in the database?"}
    C --> F
    F -->|"yes"| G["owner and scopes"]
    F -->|"no"| H["401"]
```

**How to read this diagram**

There are two moments here: creating the key at the top, and using it at the bottom.

1. **The key is created** and shown to the owner exactly once.
2. **Only the prefix and a hash** go into the database. A hash is calculated from the key, but you can't calculate the key back from it.
3. **Later, a request comes with the key.** Your program calculates the hash of it in the same way.
4. **Is this hash in the database?** If yes, you know the owner and what they may do. If not, 401.

If somebody steals your database, they only have hashes. They can't log in anywhere with them.

This is also why you can never show a lost key again. You don't have it any more. The owner has to create a new one.

## 3. What belongs to a key

- **An owner.** A key without an owner is never deleted, because nobody dares to.
- **A name**, given by the user: "Nightly import".
- **Scopes:** a key for reading can't write ([6: Roles, attributes and scopes](../topic_02_authorization/06_rbac_abac_scopes.md)).
- **An expiry date.** 90 days as the default, and a reminder by email two weeks before.
- **Limits:** requests per minute, and with AI applications, above all **dollars per month**.
- **Last used:** you can delete what hasn't been used for 6 months.

One key per use. If the import, the website and the test all use the same one, you can't block any of them without affecting the others.

## 4. Exchanging without an interruption

```mermaid
sequenceDiagram
    participant C as Customer's program
    participant A as Your API
    Note over C,A: key 1 is active
    C->>A: create key 2
    Note over C,A: both are valid
    C->>C: enter key 2 everywhere
    C->>A: "last used" of key 1 is old
    C->>A: block key 1
    Note over C,A: only key 2 is valid
```

**How to read this diagram**

A customer wants to replace their key without their program failing for even a second. Time runs from top to bottom, and the notes show which keys are valid.

1. **At the beginning,** only key 1 is active.
2. **Key 2 is created.** Now both are valid.
3. **The customer enters key 2 everywhere,** in all their programs, at their own pace.
4. **They look at "last used" of key 1.** If it was used a minute ago, they've forgotten a program somewhere. If it's a week old, nobody needs it any more.
5. **Key 1 is blocked.**

The time with two valid keys is the trick. If there could only be one, there'd be a gap between "old one off" and "new one entered", in which nothing works.

That's why every owner must be able to have at least two active keys at the same time. If there's only one, every exchange is a small outage, and so it never happens. `last_used` shows whether the old one is still being used somewhere.

And for the emergency: blocking has to work immediately, with one click, without asking anybody.

## 5. When a key has leaked

1. **Block it immediately.** Not "first find out whether somebody has used it".
2. Create a new one and enter it.
3. Look in the logs: was it used, from where, for what?
4. Remove the cause. Deleting it from Git isn't enough, because it's still in the history ([Undoing changes safely](../../02_git_and_command_line/topic_01_command_line_and_git_basics/03_undoing_changes.md)).
5. Set a warning for unusual use, so that you notice it sooner next time.

A simple search for keys in your own files, as `gitleaks` does it more thoroughly:

```python
import re

PATTERNS = {"own key": r"acme_(?:live|test)_[0-9a-f]{8}_[0-9a-f]{48}[0-9A-Za-z]{6}", "AWS": r"\bAKIA[0-9A-Z]{16}\b",
            "GitHub": r"\bghp_[A-Za-z0-9]{36}\b", "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----"}

def find_secrets(text: str) -> list[tuple[str, int]]:
    return [(name, text[:m.start()].count("\n") + 1) for name, p in PATTERNS.items() for m in re.finditer(p, text)]

print(find_secrets(f"import os\nMODEL = 'x'\nKEY = '{k}'\n"))        # [('own key', 3)]
```

This belongs in a pre-commit hook and in CI ([10: Managing secrets](../topic_03_api_and_ai_security/10_secrets_management.md)).

## 6. When a key isn't enough

- **In the browser or in an app.** Everything that's there can be read by everybody. A key for a model API never belongs in JavaScript. The request goes to your backend, and only that has the key.
- **If it's about a person.** A key says "Globex's program", not "Asha". For people, you need a login.
- **If an application acts for a user in another system.** That's what OAuth is for ([5: OAuth 2.0, OpenID Connect and SSO](05_oauth_and_oidc.md)).
- **Between your own services in the cloud.** Use roles, so that there's no secret at all ([IAM: Users, Roles, Policies and Permissions](../../12_aws/topic_01_foundations_and_iam/02_iam_fundamentals.md)).
- **For very sensitive things.** A key is valid for whoever has it. More secure are signed requests: the secret isn't sent at all, but only used to calculate a signature. AWS works like this, and so do many webhooks:

```python
def sign(secret: str, timestamp: int, body: bytes) -> str:
    return hmac.new(secret.encode(), f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()

def verify(secret: str, timestamp: int, body: bytes, signature: str, now: int) -> bool:
    return abs(now - timestamp) <= 300 and hmac.compare_digest(sign(secret, timestamp, body), signature)

s = sign("whsec_demo", 1_000, b'{"paid": true}')
print(verify("whsec_demo", 1_000, b'{"paid": true}', s, 1_060), verify("whsec_demo", 1_000, b'{"paid": false}', s, 1_060),
      verify("whsec_demo", 1_000, b'{"paid": true}', s, 9_000))          # True False False
```

The second attempt fails because the content was changed, and the third because the message is too old. So nobody can record a message and send it again later (**replay attack**).

## How an AI Engineer uses this

Your company offers an API for extracting data from invoices. The first customer gets a key by email. So does the second. After a year, there are 60 keys in a table, in plain text, without owners, all with full rights.

You rebuild it without breaking anything:

- New table with hashes. For the old keys, you calculate the hash and delete the plain text. For customers, nothing changes.
- A page where customers create, name and block their keys themselves.
- New keys have an expiry date and a monthly limit in dollars. Old ones get one in three months, with two emails beforehand.
- `last_used` shows that 23 of the 60 haven't been used for half a year. You block them, and nobody complains.

Two months later, a customer writes: their key had been in a public repository. They'd already blocked it themselves, and the limit of 50 dollars had stopped the damage at 50 dollars.

## Common mistakes

- Plain text in the database.
- `random` instead of `secrets`.
- A key in the address or in the log.
- One key for everything, without an expiry date.
- Only one active key possible.
- A model key in the frontend.
- Rate limits by number, but none by costs.

## Interview questions with answers

**Question 1: How would you design API keys for a product?**

**Answer:** A recognisable prefix with the environment, a public ID, a secret with at least 128 bits from a secure random generator, and a checksum. Shown once, stored only as SHA-256, found through the ID. Each key has an owner, a name, scopes, an expiry date, limits for requests and costs, and the time of the last use. At least two at the same time, so that they can be exchanged. Blocking works immediately. It's sent in the `Authorization` header.

**Why it matters:** A design question that covers security, use and operation.

**Real example:** Because of the prefix, GitHub reported a leaked key of a customer to us, 40 seconds after it had been uploaded. It was blocked before anybody used it.

**Follow-up:** Why SHA-256 here, and not Argon2? **Answer:** The key is real randomness, so it can't be guessed even with a fast function. With passwords, which people think up, that's different. And the check happens with each request, so it should be quick.

---

**Question 2: A key for your model provider was published on GitHub. What do you do?**

**Answer:** Block it immediately, then create and distribute a new one. After that, I check the consumption and the logs for foreign use, and inform the people responsible. I remove it from the code, but I don't rely on this, because it's in the history and on copies. So that it doesn't happen again: a secret scan before each commit and in CI, the key in a secret store, one key per environment, and a spending limit at the provider.

**Why it matters:** The order counts. Whoever begins with cleaning up the history gives an attacker time.

**Real example:** In a public repository, a key was used after four minutes. The limit of 100 dollars per month prevented worse.

**Follow-up:** What if blocking it interrupts production? **Answer:** I'd accept a short interruption. And I'd make sure afterwards that exchanging it takes a minute and not an hour.

### More questions, short answers

1. **Why a public ID in the key?** To find the row quickly and to display it without revealing the secret.
2. **What's `last_used` for?** To recognise unused keys and to know when an old one can be blocked.
3. **How do you protect webhooks?** With a signature over the time and content, and a short time window.
4. **May a key be in the frontend?** No, everything there is public.

## Quick revision

```text
prefix_environment_id_secret+checksum -> show once -> SHA-256 in the table
```

- Owner, name, scopes, expiry, limit, last used.
- Two at the same time, for exchanging.
- Leak: block first, then investigate.
- People: login. Your own cloud: roles.

## Quick self-check

1. A customer has lost their key. Can you send it to them again?
2. Why is a limit by costs more important for an AI API than one by requests?
3. Somebody records your webhook and sends it again an hour later. What stops it?

<details>
<summary>Answers</summary>

1. No, you only have the hash. They create a new one.
2. A single request with a large context can cost a thousand times as much as a small one.
3. The timestamp in the signature. It's older than 5 minutes.

</details>

## Resources

- [OWASP: secrets management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html): the whole life of a secret
- [GitHub: secret scanning](https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning): how leaked keys are found
- [gitleaks](https://github.com/gitleaks/gitleaks): search your own repository

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Authentication: who are you?.

**Previous:** [2: Passwords, sessions and cookies](02_passwords_sessions_cookies.md) · **Next:** [4: JWT access and refresh tokens](04_jwt.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2010_auth_and_ai_security/topic_01_authentication/03_api_keys.md)*
