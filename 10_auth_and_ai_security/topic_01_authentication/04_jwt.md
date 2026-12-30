# 4: JWT access and refresh tokens

**[Topic 1: Authentication: who are you?](../README.md#topic-1-authentication-who-are-you)** · **Sub-topic 4 of 12** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [3: API keys](03_api_keys.md) · **Next:** [5: OAuth 2.0, OpenID Connect and SSO](05_oauth_and_oidc.md)

---

## Overview

A **JWT** (JSON Web Token, spoken "jot") is a small signed document: "This is Asha, issued by this login service, valid until 10:15." Every service can check the signature without asking anybody. That's its strength, and also its weakness: once issued, it can hardly be taken back. In this sub-topic, you create, check and deliberately break tokens.

**After this sub-topic you can**

- read a JWT and say what's in it
- sign and check it correctly, with a shared secret and with a key pair
- explain why access tokens live briefly and refresh tokens long
- solve logout and theft
- recognise the classic mistakes when checking

**Why an AI Engineer needs it:** you'll receive a JWT from nearly every login service (Cognito, Entra ID, Auth0, Google), and have to check it in your FastAPI application. Mistakes in this mean that anybody can pretend to be anybody.

## 1. What's in it

Three parts, separated by dots: header, content, signature.

```shell
uv add "pyjwt[crypto]"
```

```python
import base64
import json
from datetime import UTC, datetime, timedelta
import jwt

SECRET = "a-secret-with-at-least-32-characters!!"
now = datetime.now(UTC)
token = jwt.encode({"iss": "https://login.example.com", "aud": "chat-api", "sub": "user-17", "scope": "chat:write",
                    "iat": now, "exp": now + timedelta(minutes=15), "jti": "b7c1"}, SECRET, algorithm="HS256")

def peek(part: str) -> dict:
    return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))

header, payload, signature = token.split(".")
print(peek(header))
print({k: v for k, v in peek(payload).items() if k not in ("iat", "exp")})
```

```text
{'alg': 'HS256', 'typ': 'JWT'}
{'iss': 'https://login.example.com', 'aud': 'chat-api', 'sub': 'user-17', 'scope': 'chat:write', 'jti': 'b7c1'}
```

We read it **without the secret**. So: a JWT is **signed, not encrypted**. Everybody who has it can read it. Never put anything secret in it: no passwords, no salaries, no health data.

| Field | Meaning |
|---|---|
| `iss` | Who issued it |
| `sub` | Who it's about |
| `aud` | For whom it's intended |
| `exp` | Valid until |
| `iat` | Issued at |
| `jti` | A unique ID of the token |
| `scope` | What it permits |

## 2. Checking

```python
def verify(token: str) -> dict:
    return jwt.decode(token, SECRET, algorithms=["HS256"], audience="chat-api", issuer="https://login.example.com",
                      options={"require": ["exp", "iss", "aud", "sub"]}, leeway=10)

print(verify(token)["sub"])                                                              # user-17

def attempt(name: str, t: str) -> None:
    try:
        verify(t)
        print(f"{name:16} accepted")
    except jwt.InvalidTokenError as error:
        print(f"{name:16} rejected: {type(error).__name__}")

claims = {"iss": "https://login.example.com", "aud": "chat-api", "sub": "admin", "exp": now + timedelta(minutes=15)}
changed = base64.urlsafe_b64encode(json.dumps({**peek(payload), "sub": "admin"}).encode()).decode().rstrip("=")
attempt("content changed", f"{header}.{changed}.{signature}")
attempt("expired", jwt.encode({**claims, "exp": now - timedelta(minutes=5)}, SECRET, "HS256"))
attempt("other service", jwt.encode({**claims, "aud": "wiki"}, SECRET, "HS256"))
attempt("other issuer", jwt.encode({**claims, "iss": "https://evil.example"}, SECRET, "HS256"))
attempt("no signature", jwt.encode(claims, None, "none"))
attempt("no expiry", jwt.encode({k: v for k, v in claims.items() if k != "exp"}, SECRET, "HS256"))
```

```text
content changed  rejected: InvalidSignatureError
expired          rejected: ExpiredSignatureError
other service    rejected: InvalidAudienceError
other issuer     rejected: InvalidIssuerError
no signature     rejected: InvalidAlgorithmError
no expiry        rejected: MissingRequiredClaimError
```

Each of these lines is an attack that has really worked somewhere. What matters:

- **`algorithms` is fixed by you**, never taken from the header of the token. Otherwise somebody sends `"alg": "none"` and signs nothing at all.
- **`audience`:** a genuine token for the wiki must not work here.
- **`issuer`:** only your login service.
- **`leeway`:** a few seconds of tolerance, because clocks are never exactly the same.

`jwt.decode(..., options={"verify_signature": False})` is for looking at it when searching for mistakes, and never for real use.

```mermaid
flowchart LR
    A["token"] --> B{"signature right,<br/>with MY algorithm?"} -->|"yes"| C{"still valid?<br/>exp"} -->|"yes"| D{"from my issuer?<br/>iss"} -->|"yes"| E{"meant for me?<br/>aud"} -->|"yes"| F["accept"]
    B -->|"no"| X["401"]
    C -->|"no"| X
    D -->|"no"| X
    E -->|"no"| X
```

**How to read this diagram**

A token arrives. Four questions are asked, and each one must be answered with yes. A single no leads to a 401.

1. **Is the signature right, with MY algorithm?** You decide which algorithm is used, and not the token. Otherwise, an attacker could write "no signature needed" into it.
2. **Is it still valid (`exp`)?**
3. **Is it from my issuer (`iss`)?** Anybody can run a login service and sign tokens.
4. **Is it meant for me (`aud`)?** A token for the calendar service mustn't open your chat API, even if it's real.

The first one is nearly never forgotten, because the library does it. The last one is forgotten often, because everything works without it. So write a test with a token for a different recipient, and expect a 401.

## 3. One secret or a key pair?

With **HS256**, issuer and checker use the **same** secret. Whoever can check can also issue. That's fine if both are the same program.

With **RS256** or **ES256**, there's a private key for signing and a public one for checking. The login service keeps the private one. All others only get the public one and can't create tokens:

```python
from cryptography.hazmat.primitives.asymmetric import ec

private = ec.generate_private_key(ec.SECP256R1())
public = private.public_key()
t = jwt.encode(claims, private, algorithm="ES256", headers={"kid": "2026-12"})
print(jwt.get_unverified_header(t))
print(jwt.decode(t, public, algorithms=["ES256"], audience="chat-api")["sub"])
```

```text
{'alg': 'ES256', 'kid': '2026-12', 'typ': 'JWT'}
admin
```

`kid` (key ID) says which key was used. The login service publishes all of its public keys at an address, the **JWKS**. So it can exchange keys without anybody having to change anything. PyJWT loads them for you and keeps them in memory:

```python
jwks = jwt.PyJWKClient("https://login.example.com/.well-known/jwks.json", cache_keys=True)

def verify_external(token: str) -> dict:
    key = jwks.get_signing_key_from_jwt(token)
    return jwt.decode(token, key, algorithms=["RS256", "ES256"], audience="chat-api", issuer="https://login.example.com")
```

This is the code you need for Cognito, Entra ID or Auth0. Only the addresses differ. With Amazon Cognito, note that its access tokens have no `aud`, but a `client_id` that you check instead.

```mermaid
flowchart LR
    subgraph H["HS256: one secret"]
        A["login service<br/>secret"] -->|"token"| B["service<br/>the same secret:<br/>could issue tokens too"]
    end
    subgraph R["RS256: a key pair"]
        C["login service<br/>private key"] -->|"token"| D["service<br/>public key:<br/>can only check"]
    end
```

**How to read this diagram**

In both boxes, a login service issues tokens, and another service checks them. The difference is which secret each of them has.

1. **HS256:** both have the same secret. The service can check tokens with it, but it could also issue some itself. If you have ten services, the secret is in ten places. If one of them is broken into, the attacker can turn themselves into any user.
2. **RS256:** the login service has a private key and signs with it. The others only have the public key. With it, you can check but not sign. It may even be published on the internet.

So: if one single program issues and checks, HS256 is enough. As soon as several services are involved, take the key pair.

## 4. Access and refresh tokens

A token can't be taken back: every service only checks the signature and the time. If it's stolen, it's valid until it expires. So it has to live **briefly**. But nobody wants to log in every 15 minutes. The solution is two tokens:

| | Access token | Refresh token |
|---|---|---|
| Lives | 5 to 60 minutes | Days to weeks |
| Is sent to | Every API | Only to the login service |
| Form | JWT, checked without a database | Random text, stored as a hash |
| Can be withdrawn | No, but it expires soon | Yes, at once |

```mermaid
sequenceDiagram
    participant A as App
    participant L as Login service
    participant S as Chat API
    A->>L: login
    L-->>A: access (15 min), refresh (30 days)
    A->>S: request with access
    S-->>A: answer
    Note over A,S: 15 minutes later
    A->>S: request with access
    S-->>A: 401 expired
    A->>L: refresh 1
    L-->>A: new access, refresh 2
    Note over L: refresh 1 is used up
```

**How to read this diagram**

An app gets two tokens at login. Time runs from top to bottom.

1. **The access token** is valid for 15 minutes. It's sent along with every request.
2. **The refresh token** is valid for 30 days. It's only used to get new access tokens.
3. **After 15 minutes,** the API refuses the access token.
4. **The app goes to the login service with refresh 1** and gets a new access token **and** a new refresh token.
5. **Refresh 1 is now used up.**

The user doesn't notice anything. They stay logged in for 30 days, although each access token only lives for 15 minutes.

Why two of them? The access token travels a lot and could be stolen more easily, so it only lives briefly. The other is rarely sent, and only to one place.

With each use, the refresh token is exchanged for a new one (**rotation**). This makes theft visible: if an old one is used a second time, then either the user or a thief has a copy. In that case, the whole **family** is blocked:

```python
import hashlib
import secrets

REFRESH: dict[str, dict] = {}
digest = lambda s: hashlib.sha256(s.encode()).hexdigest()

def issue(user: str, family: str | None = None) -> str:
    raw = secrets.token_urlsafe(32)
    REFRESH[digest(raw)] = {"user": user, "family": family or secrets.token_hex(4), "used": False, "blocked": False}
    return raw

def rotate(raw: str) -> str | None:
    row = REFRESH.get(digest(raw))
    if row is None or row["blocked"]:
        return None
    if row["used"]:                                        # somebody has a copy
        for r in REFRESH.values():
            if r["family"] == row["family"]:
                r["blocked"] = True
        return None
    row["used"] = True
    return issue(row["user"], row["family"])

first = issue("asha")
second = rotate(first)
print(second is not None, rotate(first), rotate(second))        # True None None
```

The thief used `first` a second time. From then on, `second` is also worthless, and Asha has to log in again. That's annoying for her, but the thief is out.

In practice, there's a tolerance of a few seconds, because an app sometimes sends two requests at the same time.

## 5. Logout and blocking

"Log out" with JWT means: delete the refresh token. The access token remains valid until it expires. For most applications, 15 minutes are acceptable. If not:

- **A block list** with the `jti` of the withdrawn tokens in Redis, each until its expiry. Then each request needs a query again.
- **A version per user:** `token_version` in the token and in the database. Increased when the password is changed. All old ones are then invalid.
- **For dangerous actions**, ask again: "Please enter your password to delete the account."

If you need a query for each request anyway, consider honestly whether an ordinary session wouldn't be simpler ([2: Passwords, sessions and cookies](02_passwords_sessions_cookies.md)).

## 6. Where does the browser store it?

| Place | Risk |
|---|---|
| `localStorage` | Every script on the page can read it. One XSS hole, and it's gone |
| In memory of the page | Gone when reloading, but hard to steal |
| `HttpOnly` cookie | Not readable for scripts. Pay attention to CSRF |

Today's recommendation for web applications is a **backend for frontend**: the browser only has a session cookie, and your backend keeps the tokens. So no token gets into the browser at all.

## How an AI Engineer uses this

Your chat API gets tokens from the company's Entra ID. In the test, everything works. A colleague from security sends you a token from **another** application of the same company, and your API accepts it.

The cause: `audience` was missing in the check, because it had caused an error during development, and somebody had written `verify_aud: False`. So any of the 200 applications of the company could have called your API in the name of its users.

You add the check, and write five tests: wrong audience, wrong issuer, expired, changed, without a signature. The tests stay in the project. Because this kind of mistake doesn't show itself: everything works, and it works for too many.

## Common mistakes

- Reading the content without checking the signature.
- Taking the algorithm from the token.
- Not checking `aud` or `iss`.
- Secret data in the content.
- An access token that's valid for 30 days.
- Weak secrets such as `secret`. With HS256, these can be guessed on your own computer, without any server noticing.
- Rights in the token that haven't been valid for a long time. After a change of role, the old ones are valid until it expires.

## Interview questions with answers

**Question 1: How does a JWT work, and what do you check?**

**Answer:** It consists of a header, content and signature, encoded in Base64, so readable for everybody. The signature proves that the content comes from the issuer and hasn't been changed. I check the signature with an algorithm that I determine, the expiry, the issuer and the audience, and require that these fields are there. With external login services, I load the public keys from the JWKS address and choose by `kid`. After that comes authorisation, because a valid token doesn't yet mean that somebody may do this.

**Why it matters:** Many only name the signature. Audience and algorithm are the points at which real systems fail.

**Real example:** We accepted tokens from other applications of the same company because `aud` wasn't checked.

**Follow-up:** HS256 or RS256? **Answer:** HS256 only if the issuer and checker are the same program. As soon as several services check, asymmetric, so that they can't issue tokens themselves.

---

**Question 2: How do you log out a user with JWTs?**

**Answer:** I delete the refresh token on the server, and the client discards the access token. It remains technically valid until it expires, so it's short, for example 15 minutes. If that isn't enough, I use a block list by `jti` in Redis, or a version number per user. When a password is changed, all refresh tokens are deleted. If immediate blocking is a central requirement, server-side sessions are the simpler choice.

**Why it matters:** The question shows whether you know the price of statelessness.

**Real example:** For an administration area, we had chosen sessions, and JWTs for the public API. Two different needs, two solutions.

**Follow-up:** How do you notice a stolen refresh token? **Answer:** Through rotation. If one that's already been used appears again, there are two owners, and I block the whole family.

### More questions, short answers

1. **Is a JWT encrypted?** No, only signed. Everybody can read it.
2. **What's JWKS?** The address at which a login service publishes its public keys.
3. **Why `leeway`?** Clocks of different servers aren't exactly the same.
4. **What's `jti` for?** To name a single token, for example for a block list.

## Quick revision

```text
header.payload.signature      readable, but can't be changed
check: signature + fixed algorithm + exp + iss + aud
access: 15 minutes, JWT.  refresh: 30 days, random, stored, rotated
```

- HS256: one program. RS256/ES256: several services.
- Nothing secret in it.
- Logout: delete refresh, access expires.

## Quick self-check

1. You change `sub` to "admin" and encode it again. Why doesn't it work?
2. Asha loses the role "hr". Her token is still valid for 12 minutes. What can happen?
3. Your check works, but `aud` is switched off. Who can now call your API?

<details>
<summary>Answers</summary>

1. The signature no longer fits the content, and without the key you can't create a new one.
2. For 12 minutes, she still has the old rights if they're only read from the token. For sensitive things, check in the database.
3. Everybody with a genuine token from the same login service, for whatever application.

</details>

## Resources

- [jwt.io](https://www.jwt.io/): look at tokens (never enter real ones)
- [PyJWT documentation](https://pyjwt.readthedocs.io/en/stable/): all options
- [OWASP: JSON Web Token cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html): attacks and counter-measures

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Authentication: who are you?.

**Previous:** [3: API keys](03_api_keys.md) · **Next:** [5: OAuth 2.0, OpenID Connect and SSO](05_oauth_and_oidc.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2010_auth_and_ai_security/topic_01_authentication/04_jwt.md)*
