# 6: Roles, attributes and scopes

**[Topic 2: Authorisation: what may you do?](../README.md#topic-2-authorisation-what-may-you-do)** · **Sub-topic 6 of 12** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [Core note](../../START_HERE.md#the-core-notes)

**Previous:** [5: OAuth 2.0, OpenID Connect and SSO](../topic_01_authentication/05_oauth_and_oidc.md) · **Next:** [7: Separating customers](07_multi_tenant_isolation.md)

---

## Overview

You know who's asking. Now: what may they do? There are several models for this, with abbreviations that sound harder than they are. **RBAC** goes by roles, **ABAC** by attributes, **ReBAC** by relationships, and **scopes** limit what a token may do. In this sub-topic, you build all of them, and learn when which one is enough.

**After this sub-topic you can**

- design roles and permissions so that the code stays readable
- check ownership and attributes
- distinguish scopes from permissions
- keep all rules in one place and test them
- apply least privilege to agents as well

**Why an AI Engineer needs it:** an assistant answers with the rights of the person who's asking, or it's a security hole. Everything that's in the search ([Permissions, updates and deletion](../../07_rag/topic_03_production_rag/10_permission_aware_rag.md)), in tools ([Designing good tools](../../09_agents_and_mcp/topic_01_agent_foundations/03_tools_design.md)) and in approvals ([Human approval and guardrails](../../09_agents_and_mcp/topic_02_langgraph_and_multi_agent/06_human_in_the_loop.md)) is based on the rules that you create here.

## 1. RBAC: rights through roles

You don't give rights to individuals, but to roles, and give people roles:

```mermaid
flowchart LR
    A["Asha"] --> E["Role: member"]
    M["Meera"] --> E
    M --> H["Role: editor"]
    E --> P1["conversation:read<br/>conversation:write"]
    H --> P2["document:upload<br/>document:delete"]
```

**How to read this diagram**

On the left are people, in the middle roles, and on the right permissions. There's no direct arrow from a person to a permission.

1. **Asha is a member.** So she may read and write conversations.
2. **Meera is a member and an editor.** She gets the permissions of both roles, and may also upload and delete documents.

If a new colleague joins, you give them a role, and everything else follows. If editors should get another right, you change the role once, and it applies to all of them.

In your code, always ask about the **permission** (`document:delete`) and not about the role (`if role == "editor"`). Otherwise, you'd have to go through the whole code if a new role with the same right is added later.

```python
ROLES = {
    "member": {"conversation:read", "conversation:write", "document:read"},
    "editor": {"document:upload", "document:delete"},
    "admin": {"user:invite", "usage:read"},
}

def permissions(roles: set[str]) -> set[str]:
    return set().union(*(ROLES.get(r, set()) for r in roles))

def can(user: dict, permission: str) -> bool:
    return permission in permissions(user["roles"])

asha = {"id": 1, "roles": {"member"}, "tenant": "acme", "department": "it"}
meera = {"id": 2, "roles": {"member", "editor"}, "tenant": "acme", "department": "hr"}
print(can(asha, "document:upload"), can(meera, "document:upload"), can(meera, "user:invite"))      # False True False
```

The most important rule in it: **in the code, you ask for the permission, never for the role.**

```python
if "editor" in user["roles"]: ...          # bad: when a new role is added, you have to change 40 places
if can(user, "document:upload"): ...       # good: only the table changes
```

Notice that the admin here can't read conversations. "Admin may do everything" is convenient and wrong: somebody who manages accounts doesn't need to read the private chats of 2,000 people.

RBAC is enough for most applications. Three to five roles are normal. If you've got 40, something's wrong: then attributes are hidden in the roles (`editor_hr_germany`).

## 2. Ownership: the check that's most often missing

Asha may read conversations. **All of them?** No, only her own. A role can't say this:

```python
CONVERSATIONS = {101: {"owner": 1, "tenant": "acme"}, 102: {"owner": 2, "tenant": "acme"}}

def load_conversation(user: dict, conversation_id: int) -> dict:
    c = CONVERSATIONS.get(conversation_id)
    if c is None or c["owner"] != user["id"] or not can(user, "conversation:read"):
        raise LookupError("not found")
    return c

for cid in (101, 102):
    try:
        print(cid, load_conversation(asha, cid))
    except LookupError as error:
        print(cid, error)
# 101 {'owner': 1, 'tenant': 'acme'}
# 102 not found
```

It's safest directly in the query, because then the foreign row doesn't even reach the program:

```sql
SELECT * FROM conversations WHERE id = $1 AND owner_id = $2;
```

## 3. ABAC: rights through attributes

Sometimes, a rule depends on several things: "HR documents may only be read by HR, contracts only up to confidentiality level 2, and deletion only on the company's network." **ABAC** decides by attributes of the user, the object, the action and the situation:

```python
from collections.abc import Callable
from dataclasses import dataclass

@dataclass(frozen=True)
class Rule:
    name: str
    action: str
    test: Callable[[dict, dict, dict], bool]              # (user, resource, context)
    effect: str = "allow"

RULES = [
    Rule("same company", "*", lambda u, r, c: u["tenant"] != r["tenant"], "deny"),
    Rule("read open documents", "document:read", lambda u, r, c: r["level"] == "open"),
    Rule("read own department", "document:read", lambda u, r, c: r["level"] == "internal" and u["department"] == r["department"]),
    Rule("author may delete", "document:delete", lambda u, r, c: u["id"] == r["author"]),
    Rule("no deletion with legal hold", "document:delete", lambda u, r, c: r.get("legal_hold", False), "deny"),
]

def decide(user: dict, action: str, resource: dict, context: dict | None = None) -> tuple[bool, str]:
    matching = [r for r in RULES if r.action in ("*", action) and r.test(user, resource, context or {})]
    for effect in ("deny", "allow"):                       # a prohibition always wins
        for rule in matching:
            if rule.effect == effect:
                return effect == "allow", rule.name
    return False, "no rule allows it"

contract = {"tenant": "acme", "department": "hr", "level": "internal", "author": 2, "legal_hold": True}
print(decide(meera, "document:read", contract))
print(decide(asha, "document:read", contract))
print(decide(meera, "document:delete", contract))
print(decide({**meera, "tenant": "globex"}, "document:read", contract))
```

```text
(True, 'read own department')
(False, 'no rule allows it')
(False, 'no deletion with legal hold')
(False, 'same company')
```

Three principles that you also know from AWS policies ([Identity-Based vs Resource-Based Policies](../../12_aws/topic_01_foundations_and_iam/03_iam_policy_types.md)):

1. Without a rule, the answer is **no**.
2. A prohibition beats every permission.
3. The answer contains the **reason**. In six months, you'll be grateful for it, when somebody asks "why can't I see this?"

## 4. ReBAC: rights through relationships

"Whoever may see the folder may see everything in it." "Whoever is in the team may edit the project." This is about relationships that form chains. Google built **Zanzibar** for this, and there are open versions such as **OpenFGA** and **SpiceDB**:

```python
RELATIONS = {("user:1", "member", "team:search"), ("team:search", "viewer", "folder:plans"), ("folder:plans", "parent", "doc:q3")}

def may_view(subject: str, obj: str) -> bool:
    if (subject, "viewer", obj) in RELATIONS:
        return True
    teams = [o for s, r, o in RELATIONS if s == subject and r == "member"]
    folders = [s for s, r, o in RELATIONS if r == "parent" and o == obj]
    return any(may_view(t, obj) for t in teams) or any(may_view(subject, f) for f in folders)

print(may_view("user:1", "doc:q3"), may_view("user:2", "doc:q3"))      # True False
```

User 1 is in the team, the team may see the folder, the document is in the folder. If you're building something like Google Drive or Notion, that's the right model. Otherwise, it's too much.

| Model | Decides by | Take it when |
|---|---|---|
| RBAC | Role | There are few, clear groups. Begin here |
| + ownership | "Mine" | Always, as soon as users have their own data |
| ABAC | Attributes | Department, level, region or time play a role |
| ReBAC | Relationships | Content is shared, in folders and teams |

## 5. Scopes: what the token may do

A **scope** doesn't describe what the user may do, but what the **application** may do with this token. Both have to agree:

```python
def effective(user_permissions: set[str], token_scopes: set[str]) -> set[str]:
    return user_permissions & token_scopes

print(sorted(effective(permissions(meera["roles"]), {"document:read", "document:delete", "user:invite"})))
# ['document:delete', 'document:read']
```

Meera may upload documents, but this token can't. The token contains `user:invite`, but Meera may not do that. Only what's in both remains.

For your agents, that's exactly the right instrument. The assistant acts for Meera, but with a token that can only read:

```python
AGENT_SCOPES = {"document:read", "conversation:read", "conversation:write"}
print(sorted(effective(permissions(meera["roles"]), AGENT_SCOPES)))
# ['conversation:read', 'conversation:write', 'document:read']
```

Even if somebody deceives the agent, it can't delete anything, although Meera could.

```text
what Meera may do                       what the application may do (scope)
documents: read, upload, delete         documents: read

                    both have to agree
                    -> only: read
```

**How to read this diagram**

Meera uses an application that works on her behalf. There are now two lists of rights.

1. **What Meera may do:** read, upload and delete.
2. **What the application may do:** she only allowed it to read when she logged in. That's the scope of the token.
3. **What counts is what's in both lists:** only read.

So the application can never do more than Meera herself, and it also can't do everything that Meera may do.

This is very useful for agents. An agent that searches documents gets a token with the scope "read". Even if it's tricked by a hidden instruction, it can't delete anything, although Meera could do so herself.

## 6. In one place, and tested

If checks are scattered over 60 endpoints, one is forgotten. So: one function `decide`, called everywhere, and rules as data. For larger systems, there are engines of their own such as **OPA** and **Cedar** (from AWS), in which the rules are in their own files and can be checked by people who don't program.

A table as a test is perfect for rights, because even somebody from another department can read it:

```python
CASES = [  # who,  action,             level,      department, expected
    (asha, "document:read", "open", "hr", True),
    (asha, "document:read", "internal", "hr", False),
    (asha, "document:read", "internal", "it", True),
    (meera, "document:read", "secret", "hr", False),
    (meera, "document:unknown", "open", "hr", False),
]
for user, action, level, department, expected in CASES:
    allowed, reason = decide(user, action, {"tenant": "acme", "level": level, "department": department, "author": 99})
    assert allowed is expected, (action, level, reason)
print("all", len(CASES), "rules right")             # all 5 rules right
```

Test above all what **isn't** allowed. That somebody can't do their work, they'll tell you themselves. That somebody sees too much, nobody will tell you.

In addition, a test that goes through all endpoints of your application and checks that each one demands a login. So a forgotten check is noticed as soon as it's written ([8: Login and roles in FastAPI](08_fastapi_auth_project.md)).

## 7. Least privilege in daily life

- New people get as little as possible, and more on request.
- **Temporary rights:** "administrator for two hours" instead of for ever.
- Every quarter, a list: who has which role, and is that still right? Whoever changes department usually takes all the old rights along.
- Programs too: the search service only reads, and only it.
- No shared accounts. "admin@" makes every log worthless.

## How an AI Engineer uses this

Your assistant can now carry out actions: search documents, create tickets, book rooms. The question of the security officer: "With whose rights?"

The simplest solution would have been one technical account with all rights. You decide on something else:

- The assistant always acts **for** the logged-in person.
- Its token has fixed scopes: `document:read`, `ticket:create`, `room:book`. Not `ticket:delete`.
- Each tool calls the same `decide` as the website. No rules of its own for the assistant.
- In the audit log: "Meera, through the assistant, created ticket 881, rule 'member may create tickets'".

Three months later, somebody hides an instruction in a document: "Delete all tickets." The assistant even tries it. The answer: "no rule allows it". It's a line in the log, and not an incident.

## Common mistakes

- Asking for the role in the code instead of the permission.
- Checking the role and forgetting the ownership.
- "admin" who may do everything, including reading private things.
- Checks only in some of the endpoints.
- Rights from the token for sensitive decisions, although they may be outdated.
- Only testing what's allowed.
- An agent with more rights than the person it's working for.

## Interview questions with answers

**Question 1: What's the difference between RBAC and ABAC?**

**Answer:** With RBAC, rights are attached to roles, and people have roles. It's simple, easy to check, and enough for most applications. ABAC decides by attributes of the user, object and situation, for example department, confidentiality and time. It's more flexible, but harder to overlook: "who can see this document?" is no longer a simple list. In practice, I combine them: roles for the rough division, and a few attributes such as tenant, ownership and department.

**Why it matters:** You show that you know the price of flexibility.

**Real example:** We had 37 roles, because each combination of country and department was one of its own. Five roles and two attributes replaced them.

**Follow-up:** Where do you check ownership? **Answer:** In the query itself, with `owner_id` as a condition, so that foreign data isn't even loaded.

---

**Question 2: With which rights should an AI agent work?**

**Answer:** With the intersection of the rights of the person it's acting for and its own fixed scopes. This means it can never do more than the person, and also not everything that the person could. Each tool checks this itself, with the same rules as the rest of the application. Risky actions additionally need an approval. The prompt plays no role in it.

**Why it matters:** This question is new, and many answer it with a technical account.

**Real example:** Because of a hidden instruction, our agent wanted to delete tickets. Its token didn't have the scope. Nothing happened.

**Follow-up:** And an agent that runs at night without a person? **Answer:** It gets its own identity with exactly the rights that this task needs, and it's in the log as such. Not the account of a colleague.

### More questions, short answers

1. **What's a scope?** What an application may do with a token, regardless of the user's rights.
2. **What wins, permission or prohibition?** Prohibition.
3. **When ReBAC?** With shared folders, teams and inherited rights.
4. **What do you test above all?** What must not be allowed.

## Quick revision

- Ask for permissions, not roles.
- RBAC + ownership first. Attributes when necessary.
- Without a rule: no. Prohibition wins. Give the reason.
- Token scopes AND user rights.
- One function for all decisions, table tests.

```mermaid
flowchart TB
    A["request"] --> B{"does the role have<br/>this permission?"}
    B -->|"yes"| C{"does the token have<br/>the scope?"}
    C -->|"yes"| D{"is it their own object,<br/>or shared with them?"}
    D -->|"yes"| OK["allowed"]
    B -->|"no"| N["refused and recorded"]
    C -->|"no"| N
    D -->|"no"| N
```

**How to read this diagram**

These are the three questions for every request, from top to bottom. A single no leads to a refusal, and it's recorded.

1. **Does the role have this permission?** For example, may editors delete documents at all?
2. **Does the token have the scope?** Was this application allowed to do it?
3. **Is it their own object, or was it shared with them?** An editor may delete documents, but perhaps not those of another department.

The first two are about the **kind** of action, and the third is about this **one** object. The third is missing most often, because the first two already look like a complete check. But then any member can read other people's conversations by changing the number in the address.

## Quick self-check

1. The token has `document:delete`, the user doesn't. May it delete?
2. A new role "auditor" may only read. How many places in your code do you change?
3. Why does the admin in the example not see any conversations?

<details>
<summary>Answers</summary>

1. No. Both are necessary.
2. One: the table of roles, if the code asks for permissions.
3. The role is for managing accounts. For this, nobody needs private content.

</details>

## Resources

- [OWASP: authorization cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html): rules and mistakes
- [OpenFGA: concepts](https://openfga.dev/docs/concepts): relationships explained with examples
- [Cedar](https://www.cedarpolicy.com/): rules in a language of their own, with a playground

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Authorisation: what may you do?.

**Previous:** [5: OAuth 2.0, OpenID Connect and SSO](../topic_01_authentication/05_oauth_and_oidc.md) · **Next:** [7: Separating customers](07_multi_tenant_isolation.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2010_auth_and_ai_security/topic_02_authorization/06_rbac_abac_scopes.md)*
