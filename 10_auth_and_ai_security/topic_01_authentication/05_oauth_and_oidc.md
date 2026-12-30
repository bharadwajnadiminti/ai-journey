# 5: OAuth 2.0, OpenID Connect and SSO

**[Topic 1: Authentication: who are you?](../README.md#topic-1-authentication-who-are-you)** · **Sub-topic 5 of 12** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [4: JWT access and refresh tokens](04_jwt.md) · **Next:** [6: Roles, attributes and scopes](../topic_02_authorization/06_rbac_abac_scopes.md)

---

## Overview

"Log in with Google." "This app would like to access your calendar." Behind both is **OAuth 2.0**: a user permits an application to do something in another system **without giving it their password**. **OpenID Connect** (OIDC) builds on it and adds the login. In companies, this is the basis of single sign-on: one account for everything.

**After this sub-topic you can**

- name the four roles in OAuth
- explain the authorization code flow with PKCE step by step
- distinguish access token and ID token
- log in programs without a person (client credentials)
- connect a company login in FastAPI

**Why an AI Engineer needs it:** as soon as your agent is supposed to read the user's mails, you need OAuth. As soon as your application is used in a company, you need OIDC. And it's the login for MCP servers in the network ([MCP servers with login and safety](../../09_agents_and_mcp/topic_03_mcp_and_production/09_mcp_security.md)).

## 1. The problem

In the past, an application that wanted to read your calendar asked for your Google password. It could then do **everything**, for ever, and you could only stop it by changing your password. OAuth replaces this: you log in at Google, agree to "read calendar", and the application gets a token that can do exactly this and that you can take back at any time.

The four roles:

| Role | In the example |
|---|---|
| **Resource owner** | You |
| **Client** | The application that wants something |
| **Authorization server** | Google's login service |
| **Resource server** | The calendar API |

## 2. Authorization code with PKCE

This is the normal way for people today, for web applications, mobile apps and command line programs:

```mermaid
sequenceDiagram
    participant U as User in the browser
    participant C as Your application
    participant A as Login service
    participant R as API
    C->>C: invent verifier, state, nonce
    C->>U: redirect to the login service, with challenge and state
    U->>A: log in, agree
    A->>U: redirect back with code and state
    U->>C: /callback?code=...&state=...
    C->>C: is state the same?
    C->>A: code + verifier (directly, server to server)
    A-->>C: access token, ID token, refresh token
    C->>R: request with the access token
```

**How to read this diagram**

"Log in with Google" consists of these steps. There are four participants, and time runs from top to bottom.

1. **Your application invents three random values** and remembers them.
2. **It sends the browser to the login service.** From then on, the user is on Google's page and not on yours. You never see the password.
3. **The user logs in and agrees.**
4. **The browser comes back** with a `code` in the address and with the `state` from step 1. If the state isn't the same, somebody has smuggled in a foreign login, and you stop.
5. **Your server exchanges the code for tokens,** directly and without the browser. For this, it shows the `verifier` from step 1. That proves that it's the same application that began.
6. **With the access token,** you can now call the API.

Why this detour with a **code**? Because the address in the browser isn't a safe place: it's in the history and in logs. The code alone is worthless. The tokens only come in the second, direct request.

And **PKCE** (spoken "pixy") prevents somebody who catches the code from redeeming it: at the beginning, the application invents a random text (the **verifier**), and only sends its hash (the **challenge**). When redeeming, it has to show the original.

```python
import base64
import hashlib
import secrets
from urllib.parse import parse_qs, urlencode, urlsplit

def b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")

def start_login(client_id: str, redirect_uri: str, scope: str) -> tuple[str, dict]:
    saved = {"verifier": b64(secrets.token_bytes(32)), "state": b64(secrets.token_bytes(16)), "nonce": b64(secrets.token_bytes(16))}
    url = "https://login.example.com/authorize?" + urlencode({
        "response_type": "code", "client_id": client_id, "redirect_uri": redirect_uri, "scope": scope,
        "state": saved["state"], "nonce": saved["nonce"],
        "code_challenge": b64(hashlib.sha256(saved["verifier"].encode()).digest()), "code_challenge_method": "S256"})
    return url, saved                                      # saved goes into the user's session, not into the address

url, saved = start_login("chat-app", "https://chat.example.com/callback", "openid email calendar.read")
print(sorted(parse_qs(urlsplit(url).query)))
```

```text
['client_id', 'code_challenge', 'code_challenge_method', 'nonce', 'redirect_uri', 'response_type', 'scope', 'state']
```

So that you can see the other side as well, here's a tiny login service:

```python
import time
import jwt
from cryptography.hazmat.primitives.asymmetric import ec

KEY = ec.generate_private_key(ec.SECP256R1())
CODES: dict[str, dict] = {}
REGISTERED = {"chat-app": {"https://chat.example.com/callback"}}

def authorize(url: str, user: str) -> str:
    q = {k: v[0] for k, v in parse_qs(urlsplit(url).query).items()}
    if q["redirect_uri"] not in REGISTERED[q["client_id"]]:            # compared exactly, no wildcards
        raise PermissionError("unknown redirect_uri")
    code = secrets.token_urlsafe(16)
    CODES[code] = {**q, "user": user, "expires": time.time() + 60}
    return f"{q['redirect_uri']}?{urlencode({'code': code, 'state': q['state']})}"

def token_endpoint(code: str, verifier: str, client_id: str) -> dict:
    saved_code = CODES.pop(code, None)                                 # can only be used once
    if not saved_code or saved_code["expires"] < time.time() or saved_code["client_id"] != client_id:
        raise PermissionError("invalid code")
    if b64(hashlib.sha256(verifier.encode()).digest()) != saved_code["code_challenge"]:
        raise PermissionError("wrong verifier")
    base = {"iss": "https://login.example.com", "sub": saved_code["user"], "exp": time.time() + 900}
    return {"access_token": jwt.encode({**base, "aud": "calendar-api", "scope": saved_code["scope"]}, KEY, "ES256"),
            "id_token": jwt.encode({**base, "aud": client_id, "nonce": saved_code["nonce"], "email": "asha@example.com"}, KEY, "ES256")}

def callback(url: str, saved: dict) -> dict:
    q = {k: v[0] for k, v in parse_qs(urlsplit(url).query).items()}
    if not secrets.compare_digest(q["state"], saved["state"]):
        raise PermissionError("state doesn't match")
    tokens = token_endpoint(q["code"], saved["verifier"], "chat-app")
    who = jwt.decode(tokens["id_token"], KEY.public_key(), algorithms=["ES256"], audience="chat-app", issuer="https://login.example.com")
    if who["nonce"] != saved["nonce"]:
        raise PermissionError("nonce doesn't match")
    return {"user": who["sub"], "email": who["email"], "access_token": tokens["access_token"]}

back = authorize(url, "user-17")
person = callback(back, saved)
print(person["user"], person["email"])                     # user-17 asha@example.com

def try_it(name, f):
    try: f(); print(name, "worked")
    except PermissionError as e: print(name, "->", e)

try_it("same code again", lambda: callback(back, saved))
url2, saved2 = start_login("chat-app", "https://chat.example.com/callback", "openid")
stolen = parse_qs(urlsplit(authorize(url2, "user-17")).query)["code"][0]
try_it("stolen code", lambda: token_endpoint(stolen, "guessed", "chat-app"))
try_it("foreign address", lambda: authorize(start_login("chat-app", "https://evil.example/cb", "openid")[0], "user-17"))
```

```text
user-17 asha@example.com
same code again -> invalid code
stolen code -> wrong verifier
foreign address -> unknown redirect_uri
```

The three random values each protect against something else:

| Value | Protects against |
|---|---|
| `state` | Somebody foists **their** login on you (CSRF) |
| `code_verifier` | Somebody redeems a stolen code |
| `nonce` | Somebody uses an old ID token again |

In real projects, a library such as **Authlib** does all of this. You should know the steps so that you understand its error messages.

## 3. Access token and ID token

They're mixed up all the time:

| | Access token | ID token |
|---|---|---|
| Says | "The bearer may read the calendar" | "This is Asha, she logged in at 9:00" |
| For | The API (`aud: calendar-api`) | Your application (`aud: chat-app`) |
| You | Send it on, and don't look inside | Read and check it, and never send it to an API |

OAuth alone gives you only the first. **OpenID Connect** adds the second, when the scope `openid` is requested. So: OAuth is authorisation, OIDC is authentication.

OIDC services publish everything important at a fixed address: `/.well-known/openid-configuration`. From this, a library gets all further addresses and keys.

```mermaid
flowchart LR
    P["provider"] -->|"ID token:<br/>this is Asha"| A["your application<br/>knows who logged in"]
    P -->|"access token:<br/>may read the calendar"| A
    A -->|"only the access token"| C["calendar API"]
```

**How to read this diagram**

The provider gives your application two tokens. They look alike, but they have different tasks.

1. **The ID token** says who logged in: "this is Asha". It's meant for **your application**. You read it, note who she is, and then it has done its job.
2. **The access token** says what's allowed: "may read the calendar". It's meant for the **calendar API**. Your application only passes it on and doesn't look inside.

Look at the lower arrow: only the access token goes on to the API.

A common mistake is to send the ID token to the API. It proves who somebody is, but says nothing about rights, and it's issued for a different recipient. A good API refuses it for this reason.

## 4. Without a person: client credentials

A nightly job calls an API. Nobody's sitting there who could log in. The program proves itself with its own ID and secret, and gets a token that's valid for a short time:

```python
import httpx

def fake_service(request: httpx.Request) -> httpx.Response:
    form = parse_qs(request.content.decode())
    if form["grant_type"] == ["client_credentials"]:
        return httpx.Response(200, json={"access_token": "t1", "expires_in": 3600})
    return httpx.Response(400)

class MachineToken:
    def __init__(self, http: httpx.Client, url: str, client_id: str, secret: str, scope: str):
        self.http, self.url, self.auth, self.scope = http, url, (client_id, secret), scope
        self.token, self.until = "", 0.0

    def get(self) -> str:
        if time.time() > self.until - 60:                          # renew it one minute before the end
            r = self.http.post(self.url, auth=self.auth, data={"grant_type": "client_credentials", "scope": self.scope})
            r.raise_for_status()
            self.token, self.until = r.json()["access_token"], time.time() + r.json()["expires_in"]
        return self.token

machine = MachineToken(httpx.Client(transport=httpx.MockTransport(fake_service)), "https://login.example.com/token", "nightly", "s3", "invoices:read")
print(machine.get(), machine.get())             # t1 t1    (only one request to the login service)
```

For devices without a keyboard and for command line programs, there's also the **device flow**: "Open `example.com/device` and enter the code ABCD-1234."

Two older ways that you still find in articles, and that you shouldn't use any more: the **implicit flow** (tokens in the address) and the **password grant** (the application gets the password). OAuth 2.1 removes both.

```mermaid
sequenceDiagram
    participant J as nightly job
    participant L as login service
    participant A as API
    J->>L: my ID and my secret
    L-->>J: access token, valid for an hour
    J->>A: request with the token
    A-->>J: data
```

**How to read this diagram**

A nightly job wants to get data. Nobody is sitting there who could log in. Time runs from top to bottom.

1. **The job sends its ID and its secret** to the login service. That's comparable to a user name and a password, only for a program.
2. **It gets an access token** that's valid for an hour.
3. **It sends the token along** with its request to the API.
4. **The API checks the token** and returns the data.

Why not send the secret directly to the API? Because then every API would have to know it. This way, only the login service sees it, and the API gets something that's worthless after an hour.

There's no refresh token here. When the hour is over, the job simply asks for a new one.

## 5. In companies: SSO

**Single sign-on** means: one login for all applications. For the company, it's mainly about control: when somebody leaves, one account is blocked, and all 80 applications are closed.

- **OIDC** for new applications.
- **SAML** is the older standard, based on XML. Large customers sometimes demand it. Leave this to a library or a service.
- **SCIM** creates and deletes accounts in your application automatically.

What you get in the ID token is often also the **groups** of the user. From these, you form the roles in your application ([6: Roles, attributes and scopes](../topic_02_authorization/06_rbac_abac_scopes.md)). Be careful: many groups make the token huge, so some services then only send a link to a query.

For recognising somebody again, save `iss` and `sub`, **not the email**. Emails change, and in some systems, a former employee's address is given to somebody else.

## 6. When your agent acts for a user

An assistant is supposed to read mails and suggest appointments:

- **Ask for as little as possible:** `calendar.read`, not `calendar`. Ask for more only when it's needed.
- **Store refresh tokens encrypted**, separated per user. They're as valuable as passwords ([10: Managing secrets](../topic_03_api_and_ai_security/10_secrets_management.md)).
- **Never give the token to the model.** The tool takes it from the storage. In the context, there's no token.
- **When the user takes back the permission,** you get `invalid_grant`. Then delete the token and ask politely for a new connection.
- **Approval** before the assistant sends something ([Human approval and guardrails](../../09_agents_and_mcp/topic_02_langgraph_and_multi_agent/06_human_in_the_loop.md)).

## How an AI Engineer uses this

Your assistant should be available to a customer with 2,000 employees. Their condition: login through Entra ID, and only for people in the group "AI-Pilot".

- You register your application in their Entra ID: the redirect address, the scopes `openid email`.
- In FastAPI, Authlib does the flow. After the callback, your application creates an ordinary session with a cookie. No token gets into the browser.
- The customer assigns the group to your application. From the token, you form the role `pilot`.
- When somebody is removed from the group, they're out at the next login. You set the session to 8 hours, so that's by the next day at the latest. The customer agrees to this.

It takes three days, two of which are spent on emails about the right redirect address. That's normal. Ninety percent of all problems with OAuth are an address that isn't exactly the same, down to the slash at the end.

## Common mistakes

- Using an access token as proof of who somebody is.
- Not checking `state`.
- A redirect address with a wildcard.
- A client secret in a mobile app or in JavaScript. That's what PKCE without a secret is for.
- Recognising users by their email.
- Asking for all scopes at once, just in case.
- Programming the flow yourself instead of using a library.

## Interview questions with answers

**Question 1: Explain the authorization code flow with PKCE.**

**Answer:** The application creates a random verifier and sends the user to the login service with its hash, together with `state`. The user logs in there and agrees. The service sends them back with a short-lived code. The application checks `state` and redeems the code directly with the service, showing the verifier. Because only it knows the verifier, a stolen code is worthless. It receives an access token for the API and, with OpenID Connect, an ID token about the user. The password never reaches the application.

**Why it matters:** This is the most frequent question about OAuth. Being able to say what each value is for makes the difference.

**Real example:** In a review, `state` was missing. An attacker could have connected a victim's session with their own calendar and seen all entries made afterwards.

**Follow-up:** Why not send the token directly? **Answer:** The address in the browser ends up in the history, logs and referrers. The code in it is valid for a minute and useless without the verifier.

---

**Question 2: What's the difference between OAuth 2.0 and OpenID Connect?**

**Answer:** OAuth is about permission: an application may do something in another system in the name of a user. It says nothing about who the user is. OpenID Connect is a layer on top of it for the login. It adds the ID token with the identity, the scope `openid`, and a standardised address for the configuration. For "Log in with Google", I need OIDC. For "read my calendar", OAuth is enough.

**Why it matters:** Using an access token as a login is a real security hole, because it could have been issued for another application.

**Real example:** An app accepted every valid access token of a provider as a login. Another app with the same provider could therefore log in as its own users.

**Follow-up:** Which fields of the ID token do you check? **Answer:** Signature, `iss`, `aud` with my client ID, `exp` and `nonce`. I use `iss` and `sub` together as the identification.

### More questions, short answers

1. **When client credentials?** When a program acts for itself, without a person.
2. **What's SSO?** One login for many applications, controlled in one place.
3. **What does `invalid_grant` mean when renewing?** The refresh token has expired or been withdrawn. The user has to connect again.
4. **Why not recognise users by email?** Addresses change and can be given to somebody else.

## Quick revision

- Four roles: owner, client, login service, API.
- Code + PKCE for people, client credentials for programs.
- `state`, verifier, `nonce`: three protections.
- Access token for the API, ID token for you.
- OIDC = OAuth + login. SSO = one login for everything.

## Quick self-check

1. You need the user's name. Which token do you read?
2. The login service reports `redirect_uri_mismatch`. What do you check first?
3. Your agent reads mails. Should the access token be in the prompt?

<details>
<summary>Answers</summary>

1. The ID token.
2. Whether the address is registered exactly the same: https, domain, port, path, slash at the end.
3. Never. The tool takes it from the storage. The model only sees the result.

</details>

## Resources

- [OAuth 2.0 simplified](https://www.oauth.com/): the clearest explanation, by Aaron Parecki
- [OpenID Connect: how it works](https://openid.net/developers/how-connect-works/): the official overview
- [Authlib](https://docs.authlib.org/en/latest/): the Python library, also for FastAPI

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Authentication: who are you?.

**Previous:** [4: JWT access and refresh tokens](04_jwt.md) · **Next:** [6: Roles, attributes and scopes](../topic_02_authorization/06_rbac_abac_scopes.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2010_auth_and_ai_security/topic_01_authentication/05_oauth_and_oidc.md)*
