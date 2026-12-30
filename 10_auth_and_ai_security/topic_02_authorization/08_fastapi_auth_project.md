# 8: Login and roles in FastAPI

**[Topic 2: Authorisation: what may you do?](../README.md#topic-2-authorisation-what-may-you-do)** · **Sub-topic 8 of 12** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [7: Separating customers](07_multi_tenant_isolation.md) · **Next:** [9: API security and OWASP](../topic_03_api_and_ai_security/09_api_security.md)

---

## Overview

Now everything comes together in one application: login with a password, access and refresh tokens, roles, ownership, and tests that check that nothing has been forgotten. You can use the code as the basis for your own projects. In a company, you'd replace the login part with OpenID Connect ([5: OAuth 2.0, OpenID Connect and SSO](../topic_01_authentication/05_oauth_and_oidc.md)), and everything after it would stay the same.

**After this sub-topic you can**

- build login, refresh and logout in FastAPI
- check users and permissions with dependencies
- protect data by ownership in the query
- write a test that goes through all endpoints
- replace the login without changing the rest

**Why an AI Engineer needs it:** "build an API with login and roles" is one of the most frequent practical tasks in applications. And each of your portfolio projects needs exactly this.

## 1. The plan

```mermaid
flowchart LR
    R["Request"] --> B["Read Bearer token"]
    B --> V["Check the JWT"]
    V --> U["Load the user,<br/>still active?"]
    U --> P["Permission?"]
    P --> E["Endpoint"]
    E --> O["Query with<br/>owner_id"]
```

**How to read this diagram**

This is what happens in your project with every request, from left to right.

1. **Read the token** from the header `Authorization: Bearer ...`.
2. **Check the JWT:** signature, expiry, issuer, recipient.
3. **Load the user** from the database. Are they still active? The token may be 10 minutes old, and the account may have been blocked 5 minutes ago.
4. **Check the permission.**
5. **The endpoint runs.**
6. **The query contains `owner_id`.** So even if everything before it was right, only the person's own data are returned.

Each arrow is a dependency ([Dependencies and project structure](../../05_fastapi/topic_02_structure_and_data/05_dependencies_and_structure.md)). The endpoint itself contains no security code. This way, it can't be forgotten in the middle of business logic.

The last station isn't a dependency but a habit: never load something only by its ID.

## 2. Settings, data, passwords

Install what you need first:

```shell
uv add fastapi sqlalchemy pyjwt "pwdlib[argon2]" "pydantic[email]" httpx2
```

```python
import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr
from sqlalchemy import ForeignKey, StaticPool, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

JWT_KEY = secrets.token_hex(32)                    # for real: from a secret store
ISSUER, AUDIENCE = "https://chat.example.com", "chat-api"
ACCESS, REFRESH = timedelta(minutes=15), timedelta(days=30)
hasher = PasswordHash.recommended()
DUMMY_HASH = hasher.hash(secrets.token_hex(8))

class Base(DeclarativeBase): ...

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    role: Mapped[str] = mapped_column(default="member")
    active: Mapped[bool] = mapped_column(default=True)

class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    digest: Mapped[str] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    family: Mapped[str]
    expires: Mapped[datetime]
    used: Mapped[bool] = mapped_column(default=False)

class Conversation(Base):
    __tablename__ = "conversations"
    id: Mapped[int] = mapped_column(primary_key=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    title: Mapped[str]

engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
Base.metadata.create_all(engine)
SessionLocal = sessionmaker(engine)

def get_db():
    with SessionLocal() as db:
        yield db

DB = Annotated[Session, Depends(get_db)]
```

## 3. Creating and checking tokens

```python
PERMISSIONS = {"member": {"conversation:read", "conversation:write"},
               "admin": {"conversation:read", "conversation:write", "user:manage"}}

def now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)

def access_token(user: User) -> str:
    t = datetime.now(UTC)
    return jwt.encode({"iss": ISSUER, "aud": AUDIENCE, "sub": str(user.id), "iat": t, "exp": t + ACCESS}, JWT_KEY, "HS256")

def refresh_token(db: Session, user_id: int, family: str | None = None) -> str:
    raw = secrets.token_urlsafe(32)
    db.add(RefreshToken(digest=hashlib.sha256(raw.encode()).hexdigest(), user_id=user_id,
                        family=family or secrets.token_hex(8), expires=now() + REFRESH))
    return raw

bearer = HTTPBearer(auto_error=False)

def current_user(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)], db: DB) -> User:
    problem = HTTPException(status.HTTP_401_UNAUTHORIZED, "please log in", headers={"WWW-Authenticate": "Bearer"})
    if credentials is None:
        raise problem
    try:
        claims = jwt.decode(credentials.credentials, JWT_KEY, algorithms=["HS256"], audience=AUDIENCE, issuer=ISSUER,
                            options={"require": ["exp", "sub"]})
    except jwt.InvalidTokenError:
        raise problem from None
    user = db.get(User, int(claims["sub"]))
    if user is None or not user.active:
        raise problem
    return user

CurrentUser = Annotated[User, Depends(current_user)]

def needs(permission: str):
    def check(user: CurrentUser) -> User:
        if permission not in PERMISSIONS.get(user.role, set()):
            raise HTTPException(status.HTTP_403_FORBIDDEN, "you don't have permission for this")
        return user
    return check
```

A decision that you should be able to justify: we load the user from the database with **each** request, although the token already contains the ID. This costs a query of less than a millisecond. In return, a blocked user is out immediately, and the role is always up to date. The role isn't in the token at all.

`needs("user:manage")` is a function that returns a dependency. So the protection of an endpoint is directly visible in its first line.

## 4. The endpoints for logging in

```python
app = FastAPI(title="Chat API")

class Credentials(BaseModel):
    email: EmailStr
    password: SecretStr = Field(min_length=12, max_length=128)

class Tokens(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = int(ACCESS.total_seconds())

class RefreshIn(BaseModel):
    refresh_token: str

@app.post("/auth/register", status_code=201)
def register(body: Credentials, db: DB) -> dict[str, str]:
    email = body.email.lower()
    if db.scalar(select(User).where(User.email == email)) is None:
        db.add(User(email=email, password_hash=hasher.hash(body.password.get_secret_value())))
        db.commit()
    return {"message": "If the address is new, the account has been created. Please check your email."}

@app.post("/auth/login")
def login(body: Credentials, db: DB) -> Tokens:
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    ok = hasher.verify(body.password.get_secret_value(), user.password_hash if user else DUMMY_HASH)
    if not (user and ok and user.active):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "email or password is wrong")
    tokens = Tokens(access_token=access_token(user), refresh_token=refresh_token(db, user.id))
    db.commit()
    return tokens

@app.post("/auth/refresh")
def refresh(body: RefreshIn, db: DB) -> Tokens:
    problem = HTTPException(status.HTTP_401_UNAUTHORIZED, "please log in again")
    row = db.get(RefreshToken, hashlib.sha256(body.refresh_token.encode()).hexdigest(), with_for_update=True)
    if row is None or row.expires < now():
        raise problem
    if row.used:                                                  # a copy is in circulation
        for r in db.scalars(select(RefreshToken).where(RefreshToken.family == row.family)):
            db.delete(r)
        db.commit()
        raise problem
    user = db.get(User, row.user_id)
    if not user.active:
        raise problem
    row.used = True
    tokens = Tokens(access_token=access_token(user), refresh_token=refresh_token(db, user.id, row.family))
    db.commit()
    return tokens

@app.post("/auth/logout", status_code=204)
def logout(body: RefreshIn, db: DB) -> Response:
    row = db.get(RefreshToken, hashlib.sha256(body.refresh_token.encode()).hexdigest())
    if row:
        for r in db.scalars(select(RefreshToken).where(RefreshToken.family == row.family)):
            db.delete(r)
        db.commit()
    return Response(status_code=204)
```

Look for the ideas from the previous sub-topics: `SecretStr` prevents the password from appearing in logs. Registering doesn't reveal whether an address already exists. The dummy hash hides whether the account exists. Refresh tokens are only stored as a hash and are exchanged with each use.

## 5. The endpoints with content

```python
class ConversationIn(BaseModel):
    title: str = Field(min_length=1, max_length=100)

class ConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str

Reader = Annotated[User, Depends(needs("conversation:read"))]
Writer = Annotated[User, Depends(needs("conversation:write"))]
Manager = Annotated[User, Depends(needs("user:manage"))]

@app.post("/conversations", status_code=201)
def create(body: ConversationIn, user: Writer, db: DB) -> ConversationOut:
    c = Conversation(owner_id=user.id, title=body.title)          # the owner comes from the token, not from the body
    db.add(c); db.commit()
    return c

@app.get("/conversations")
def list_conversations(user: Reader, db: DB) -> list[ConversationOut]:
    return db.scalars(select(Conversation).where(Conversation.owner_id == user.id)).all()

@app.get("/conversations/{conversation_id}")
def read(conversation_id: int, user: Reader, db: DB) -> ConversationOut:
    c = db.scalar(select(Conversation).where(Conversation.id == conversation_id, Conversation.owner_id == user.id))
    if c is None:
        raise HTTPException(404, "conversation not found")
    return c

@app.delete("/users/{user_id}", status_code=204)
def deactivate(user_id: int, manager: Manager, db: DB) -> Response:
    if user := db.get(User, user_id):
        user.active = False
        db.commit()
    return Response(status_code=204)
```

## 6. Trying it out

```python
from fastapi.testclient import TestClient

client = TestClient(app)
PASSWORD = "a long password 42"

def sign_in(email: str) -> dict:
    client.post("/auth/register", json={"email": email, "password": PASSWORD})
    return client.post("/auth/login", json={"email": email, "password": PASSWORD}).json()

def auth(tokens: dict) -> dict:
    return {"Authorization": f"Bearer {tokens['access_token']}"}

asha, ben, boss = sign_in("asha@example.com"), sign_in("ben@example.com"), sign_in("boss@example.com")
with SessionLocal() as db:
    db.scalar(select(User).where(User.email == "boss@example.com")).role = "admin"
    db.commit()

cid = client.post("/conversations", json={"title": "Notice period"}, headers=auth(asha)).json()["id"]
print("own", client.get(f"/conversations/{cid}", headers=auth(asha)).json())
print("foreign", client.get(f"/conversations/{cid}", headers=auth(ben)).status_code)
print("admin reads it", client.get(f"/conversations/{cid}", headers=auth(boss)).status_code)
print("no token", client.get("/conversations").status_code)
print("member deletes a user", client.delete("/users/2", headers=auth(asha)).status_code)
print("admin deletes a user", client.delete("/users/2", headers=auth(boss)).status_code)
print("deactivated user", client.get("/conversations", headers=auth(ben)).status_code)
new = client.post("/auth/refresh", json={"refresh_token": asha["refresh_token"]})
print("refresh", new.status_code, "again", client.post("/auth/refresh", json={"refresh_token": asha["refresh_token"]}).status_code,
      "and the new one", client.post("/auth/refresh", json={"refresh_token": new.json()["refresh_token"]}).status_code)
```

```text
own {'id': 1, 'title': 'Notice period'}
foreign 404
admin reads it 404
no token 401
member deletes a user 403
admin deletes a user 204
deactivated user 401
refresh 200 again 401 and the new one 401
```

Go through each line and say which part of the code is responsible. The admin gets a 404 for somebody else's conversation, and that's intended.

## 7. The test that finds what's been forgotten

Every endpoint needs a login, except for a short, explicit list:

```python
from fastapi.routing import APIRoute

PUBLIC = {("POST", "/auth/register"), ("POST", "/auth/login"), ("POST", "/auth/refresh"), ("POST", "/auth/logout")}

def unprotected(app: FastAPI) -> list[str]:
    found = []
    for route in app.routes:
        if not isinstance(route, APIRoute):
            continue
        path = route.path
        for name in route.param_convertors:
            path = path.replace("{" + name + "}", "1")
        for method in route.methods:
            if (method, route.path) not in PUBLIC and client.request(method, path).status_code != 401:
                found.append(f"{method} {route.path}")
    return found

print(unprotected(app))                       # []

@app.get("/debug/users")                       # quickly added on a Friday
def debug(db: DB) -> int:
    return len(db.scalars(select(User)).all())

print(unprotected(app))                       # ['GET /debug/users']
```

This one test is worth more than ten individual ones, because it also finds endpoints that are written next year by somebody who doesn't know about it.

## 8. What's still missing for real use

- **Confirming the email** and resetting the password.
- **Slowing down attempts** at login, per account and per IP address ([Caching with Redis](../../05_fastapi/topic_03_ai_api_patterns/10_redis_caching.md)).
- **HTTPS**, CORS, security headers ([9: API security and OWASP](../topic_03_api_and_ai_security/09_api_security.md)).
- **The key** from a secret store, and exchangeable ([10: Managing secrets](../topic_03_api_and_ai_security/10_secrets_management.md)).
- **Cleaning up** expired refresh tokens.
- **A second factor.**

It's precisely this list that makes a finished service attractive. When you change to one, only `current_user` changes: it checks the token with the public keys of the service, and finds or creates the user by `iss` and `sub`. Everything from section 5 on remains as it is. That's the test of whether login and authorisation are properly separated.

## How an AI Engineer uses this

In a technical interview, you get two hours: "Build an API for notes with login. Each user only sees their own." Most candidates get the login working. You use the time like this:

- 40 minutes: login with a password and access token. You leave out refresh and say why.
- 20 minutes: endpoints with `owner_id` in each query.
- 30 minutes: tests: foreign note, no token, expired token, and the test over all routes.
- 10 minutes: a README with "What's missing for production", in five points.

In the conversation afterwards, they ask about the test over all routes. "Where did you get this from?" It's the moment at which the interview goes from checking to talking shop.

## Common mistakes

- `owner_id` from the body of the request.
- The role in the token, and after a change of role, the old one is valid for a day.
- Security checks in the middle of the endpoint.
- An endpoint for debugging that remains in it.
- Returning the user object with `password_hash`, because the response model is missing.
- Only testing the successful case.

## Interview questions with answers

**Question 1: How do you organise login and rights in a FastAPI application?**

**Answer:** With a chain of dependencies. One reads the token and checks it, one loads the user and whether they're active, and one checks a permission. Endpoints only declare what they need, for example `user: Annotated[User, Depends(needs("document:upload"))]`. Ownership is part of the query. A test goes through all routes and demands 401 without a token, except for an explicit list of public ones. The login itself I prefer to leave to a service with OpenID Connect, and only the first dependency depends on it.

**Why it matters:** You show structure, and not just individual tricks.

**Real example:** When a customer wanted Entra ID, the change affected one file with 40 lines.

**Follow-up:** Why do you load the user with each request? **Answer:** So that a block and a change of role apply immediately. If the query really became a bottleneck, I'd keep it in Redis for 30 seconds.

---

**Question 2: How do you test security?**

**Answer:** I mainly test what must not work: without a token, with an expired and a manipulated one, with somebody else's object, with a role that's too low, with a deactivated user. In addition, a test over all endpoints, so that new ones can't be forgotten. In CI, there's also a check of dependencies for known holes and a search for secrets. For important systems, a penetration test by others.

**Why it matters:** Holes don't show themselves in daily use. Everything works, just for too many.

**Real example:** The test over all routes found an endpoint for debugging that returned the number of users, two days before the release.

**Follow-up:** What can't it find? **Answer:** Whether the right permission is demanded, and whether ownership is checked. For this, tests with two users per endpoint are necessary.

### More questions, short answers

1. **Why `SecretStr`?** The value doesn't appear when it's printed or logged.
2. **Why does registering always give the same answer?** So that nobody finds out which addresses have an account.
3. **What does `needs("...")` return?** A function that FastAPI uses as a dependency.
4. **Where does `owner_id` come from?** From the verified token.

## Quick revision

```text
bearer -> decode -> load user, active? -> needs(permission) -> query with owner_id
```

- Login exchangeable, authorisation yours.
- Role from the database, not from the token.
- Refresh: hash, rotation, family.
- A test over all routes.

## Quick self-check

1. Ben sends `{"title": "x", "owner_id": 1}` to `POST /conversations`. Whose conversation is it?
2. A colleague adds a route and forgets the login. When is it noticed?
3. Asha is deactivated at 10:00. Her token is valid until 10:12. Until when can she read?

<details>
<summary>Answers</summary>

1. Ben's. The field is ignored, and the owner comes from the token.
2. At the next test run, by the test over all routes.
3. Until 10:00. The user is loaded with each request.

</details>

## Resources

- [FastAPI: security](https://fastapi.tiangolo.com/tutorial/security/): the official tutorial
- [Full stack FastAPI template](https://github.com/fastapi/full-stack-fastapi-template): a complete project with login
- [OWASP: authentication cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html): a list for checking

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Authorisation: what may you do?.

**Previous:** [7: Separating customers](07_multi_tenant_isolation.md) · **Next:** [9: API security and OWASP](../topic_03_api_and_ai_security/09_api_security.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2010_auth_and_ai_security/topic_02_authorization/08_fastapi_auth_project.md)*
