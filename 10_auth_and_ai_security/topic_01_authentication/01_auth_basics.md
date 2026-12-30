# 1: Authentication and authorisation basics

**[Topic 1: Authentication: who are you?](../README.md#topic-1-authentication-who-are-you)** · **Sub-topic 1 of 12** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [Agents in production (Agents and MCP)](../../09_agents_and_mcp/topic_03_mcp_and_production/10_agents_in_production.md) · **Next:** [2: Passwords, sessions and cookies](02_passwords_sessions_cookies.md)

---

## Overview

Two words that sound alike and mean something different: **authentication** answers "who are you?", and **authorisation** answers "what may you do?" Nearly every security hole in web applications is a mistake in one of the two. This sub-topic gives you the map for the whole subject: the words, the procedures, and when you use which.

**After this sub-topic you can**

- keep authentication and authorisation apart, also in code
- explain what HTTPS protects and what it doesn't
- name the three kinds of factors
- choose the right procedure: password, API key, JWT, OAuth
- recognise where the check belongs

**Why an AI Engineer needs it:** an AI application costs money per request and often reads company data. Without a login, a stranger pays with your credit card. Without authorisation, an assistant reveals to everybody what only a few are allowed to know.

## 1. The two questions

```mermaid
flowchart LR
    R["Request"] --> A{"Who are you?<br/>authentication"}
    A -->|"unknown"| E1["401"]
    A -->|"Asha"| B{"May Asha do this?<br/>authorisation"}
    B -->|"no"| E2["403"]
    B -->|"yes"| C["Carry it out"]
```

**How to read this diagram**

Two different questions are asked one after the other. Read it from left to right.

1. **Who are you?** This is authentication. If you're unknown, you get a 401 and the way ends here.
2. **You're Asha. May Asha do this?** This is authorisation. If not, a 403.
3. **Only when both are answered with yes** is the request carried out.

A comparison from your daily work: when you log in to the company laptop, you prove who you are. Whether you can then open the folder "Salaries" is a different question, and it's asked again with every folder.

In code, these are always two steps:

```python
USERS = {"key-asha": {"id": 1, "name": "Asha", "roles": {"employee"}}, "key-meera": {"id": 2, "name": "Meera", "roles": {"employee", "hr"}}}

class HTTPError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(f"{status} {message}")

def authenticate(key: str | None) -> dict:
    user = USERS.get(key or "")
    if user is None:
        raise HTTPError(401, "please log in")
    return user

def authorise(user: dict, needed_role: str) -> None:
    if needed_role not in user["roles"]:
        raise HTTPError(403, f"needs the role {needed_role}")

def read_salaries(key: str | None) -> str:
    user = authenticate(key)
    authorise(user, "hr")
    return f"salary table for {user['name']}"

for key in (None, "key-asha", "key-meera"):
    try:
        print(read_salaries(key))
    except HTTPError as error:
        print(error)
```

```text
401 please log in
403 needs the role hr
salary table for Meera
```

**401** means "I don't know who you are" (log in, then try again). **403** means "I know you, but no" (logging in again doesn't help). The name of 401, "Unauthorized", is unfortunately misleading; it's about authentication ([HTTP methods and status codes](../../05_fastapi/topic_01_http_and_rest/01_http_methods_and_status_codes.md)).

Sometimes you answer with 404 instead of 403 on purpose: if somebody asks for `/contracts/881` and isn't allowed to see it, 403 would reveal that this contract exists.

## 2. Three kinds of proof

| Factor | Examples | How it's stolen |
|---|---|---|
| Something you **know** | Password, PIN | Guessing, leaks, fake websites |
| Something you **have** | Phone, security key | Theft; codes can be tricked out of you |
| Something you **are** | Fingerprint, face | Rare, but can't be changed |

**Multi-factor** (MFA) means two **different** kinds. A password and a security question are both knowledge, so that isn't MFA.

The strongest widespread method today is a **passkey**: your device holds a private key, and proves to the website that it has it, without sending it. A fake website gets nothing, because the key only works for the genuine address. Underneath is public-key cryptography, which you also meet with SSH ([Remotes and pull requests](../../02_git_and_command_line/topic_02_branches_and_github/05_remotes_and_pull_requests.md)) and with tokens ([4: JWT access and refresh tokens](04_jwt.md)).

## 3. HTTPS: the basis of everything

Everything in this subject assumes HTTPS. It does three things:

- **Encrypts:** somebody in the same Wi-Fi sees that you're talking to `example.com`, but not what.
- **Protects against changes** on the way.
- **Proves the server:** the certificate shows that it's really `example.com`.

What it **doesn't** do: it says nothing about who the **user** is, and it doesn't protect data on the server. "We have HTTPS" isn't an answer to "is your API secure?"

A password or key sent over plain HTTP is to be considered stolen.

## 4. The map of the methods

| Who's calling? | Method | Why |
|---|---|---|
| A person in the browser, your own application | Session cookie | Simple, can be ended at once |
| A person in a mobile app or a separate web application | Access and refresh token (often a JWT) | Works for several services |
| A person with a company account or Google | OpenID Connect | No password of your own |
| Another company's program | API key, or OAuth client credentials | No person involved |
| Your own service calls your own service | IAM role, short-lived tokens | No permanent secret |
| An application acts **for** a user in another system | OAuth 2.0 | The user agrees, and can take it back |

```mermaid
flowchart TD
    Q{"Is a person<br/>sitting there?"}
    Q -->|"no"| M{"Inside your<br/>own cloud?"}
    M -->|"yes"| IAM["Role of the cloud,<br/>no secret"]
    M -->|"no"| KEY["API key or<br/>client credentials"]
    Q -->|"yes"| L{"Is there already<br/>an account elsewhere?"}
    L -->|"yes"| OIDC["OpenID Connect"]
    L -->|"no"| S["Own login with a session,<br/>better: a finished service"]
```

**How to read this diagram**

You need a login and don't know which method fits. Answer the questions from top to bottom.

1. **Is a person sitting there?** If not, it's a program.
2. **A program inside your own cloud:** use the role that the cloud gives it. There's no secret that could be stolen.
3. **A program from outside:** an API key or client credentials.
4. **A person who already has an account elsewhere,** for example with their company or with Google: OpenID Connect. They log in there, and you never see a password.
5. **A person without one:** then you need a login of your own with a session.

And the most important advice of the whole subject: **don't build the login yourself** if you can avoid it. Password reset, MFA, locked accounts, leaked passwords: there are finished solutions for all of this, such as Amazon Cognito, Auth0, Keycloak (open source), Clerk, Supabase Auth. You should understand how it works, and leave the operation to them.

**Authorisation**, on the other hand, you always write yourself. No service knows that Asha may only see her own conversations.

## 5. Where's the check?

**On the server, with every request.** Three wrong places:

- **In the browser.** Hiding the "Delete" button is friendly, but not protection. Anybody can call the address directly.
- **Only at the entrance.** "Whoever is logged in can do everything" is the most frequent serious mistake.
- **In the prompt.** "Only show the data of the current user" isn't access control ([11: Prompt injection and AI risks](../topic_03_api_and_ai_security/11_prompt_injection.md)).

This is what the most frequent hole looks like:

```python
CONVERSATIONS = {101: {"owner": 1, "text": "my notice period"}, 102: {"owner": 2, "text": "pay rise for Ben"}}

def get_conversation_bad(user: dict, conversation_id: int) -> str:
    return CONVERSATIONS[conversation_id]["text"]              # logged in, so ok?

def get_conversation(user: dict, conversation_id: int) -> str:
    c = CONVERSATIONS.get(conversation_id)
    if c is None or c["owner"] != user["id"]:
        raise HTTPError(404, "not found")                      # the same answer in both cases
    return c["text"]

asha = authenticate("key-asha")
print(get_conversation_bad(asha, 102))                         # pay rise for Ben
try:
    get_conversation(asha, 102)
except HTTPError as error:
    print(error)                                               # 404 not found
```

Asha is properly logged in. She only changes a number in the address. This hole has a name (**broken object level authorization**) and has been number 1 in the list of the most frequent API holes for years ([9: API security and OWASP](../topic_03_api_and_ai_security/09_api_security.md)).

```mermaid
flowchart LR
    B["browser<br/>hides the button<br/>friendly, no protection"] --> S["your server<br/>checks EVERY request"]
    X["attacker with a script<br/>doesn't use your page at all"] --> S
    S -->|"allowed"| D[("data")]
    S -->|"not allowed"| N["401, 403 or 404"]
```

**How to read this diagram**

There are two ways to your server: a normal user with a browser, and an attacker with a script.

1. **The browser hides the button "Delete"** if somebody isn't an admin. That's friendly, because nobody clicks on something that doesn't work.
2. **But the attacker doesn't use your page at all.** They send the request directly to the server, and the hidden button doesn't matter to them.
3. **So the server checks every single request.** If it's allowed, it goes to the data. If not, it's refused.

Everything that runs in the browser can be changed by the user. That's also true for a hidden field `is_admin: false`.

A simple test: take the address of an admin function and call it with the token of a normal user. If you get data, the check is missing.

## 6. Three principles

- **Least privilege:** everybody and everything gets only what's necessary. This also applies to your program: the database user of the chat needs no `DROP TABLE`.
- **Defence in depth:** several layers. If one fails, the next one holds.
- **Deny by default:** what isn't expressly allowed is forbidden. A forgotten rule then leads to a complaint and not to a leak.

## How an AI Engineer uses this

You've built a prototype: a chat about company documents, at an address that nobody knows. A colleague shares it in the company chat. Three days later: 40 dollars in costs per day, and somebody asks why the assistant knows the draft of the reorganisation.

You put it in order, in this sequence:

1. **Who:** login with the company account through OpenID Connect. Half a day, because a finished service does it.
2. **What:** every conversation belongs to somebody. Documents are filtered by the groups of the user ([Permissions, updates and deletion](../../07_rag/topic_03_production_rag/10_permission_aware_rag.md)).
3. **How much:** a limit per person and day ([12: Personal data, budgets and audit logs](../topic_03_api_and_ai_security/12_privacy_and_audit.md)).
4. **Proof:** a log of who asked for what.

Next time, you'll do the first three before the first link is sent.

## Common mistakes

- Checking that somebody is logged in, but not whether this belongs to them.
- 401 and 403 mixed up.
- An address that nobody knows as protection.
- Building your own password management without need.
- Security in the frontend.
- "We'll add the login at the end." It changes every table and every query.

## Interview questions with answers

**Question 1: What's the difference between authentication and authorisation?**

**Answer:** Authentication determines who somebody is, for example with a password, a token or a passkey. Authorisation decides what this identity may do. The first happens once at the login and is then proved with each request by a cookie or token. The second has to be checked for every action and every object. If the first fails, the answer is 401, if the second fails, 403 or deliberately 404.

**Why it matters:** The definition is the beginning. The interviewer usually asks next where mistakes happen.

**Real example:** In a review, we found that every logged-in user could read other people's conversations through a changed ID. The login was perfect. The authorisation was missing.

**Follow-up:** Where would you put the check of the ownership? **Answer:** As deep as possible, ideally in the database query itself: `WHERE id = ? AND owner_id = ?`. Then it can't be forgotten in one of the endpoints.

---

**Question 2: Which method would you choose for an API that your customers' programs call?**

**Answer:** API keys or OAuth client credentials. API keys are the simplest for the customer: one value in the header. I save only their hash, give them rights and an expiry date, and allow two at the same time, so that they can be exchanged without an interruption. Client credentials exchange a secret for tokens that are only valid for a short time. This is more secure and more work for the customer. For most products, I'd begin with keys and offer the other for large customers.

**Why it matters:** It shows that you weigh up effort and security.

**Real example:** Nearly all providers of language models use API keys, and in addition offer short-lived identities for large customers.

**Follow-up:** Why no JWT with a term of one year? **Answer:** Because it can't be withdrawn easily. That's an API key with disadvantages.

### More questions, short answers

1. **What are the three factors?** Knowing, having, being.
2. **What does HTTPS not protect against?** Missing checks of rights, and mistakes on the server.
3. **What does deny by default mean?** Everything that isn't expressly allowed is forbidden.
4. **Why are passkeys safe from fake websites?** The key is tied to the genuine address and is never sent.

## Quick revision

- Who: 401. May: 403, or 404.
- With every request, on the server, for every object.
- Buy the login, write the authorisation yourself.
- Browser: session. Services: tokens or roles. Foreign programs: keys.
- Least privilege, several layers, deny by default.

## Quick self-check

1. Somebody is logged in and changes `/invoices/7` to `/invoices/8`. Which check protects?
2. Password plus the name of your first pet. Is this MFA?
3. The "Admin" button is only visible to administrators. Enough?

<details>
<summary>Answers</summary>

1. The authorisation of the object: does invoice 8 belong to this person?
2. No. Both are knowledge.
3. No. The endpoint itself has to check it.

</details>

## Resources

- [OWASP: authentication cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html): rules for logins
- [OWASP: authorization cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html): rules for rights
- [passkeys.dev](https://passkeys.dev/): how passkeys work

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of Authentication: who are you?.

**Previous:** [Agents in production (Agents and MCP)](../../09_agents_and_mcp/topic_03_mcp_and_production/10_agents_in_production.md) · **Next:** [2: Passwords, sessions and cookies](02_passwords_sessions_cookies.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2010_auth_and_ai_security/topic_01_authentication/01_auth_basics.md)*
