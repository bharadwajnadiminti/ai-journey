# Exercises for Topic 1: Authentication: who are you?

[All topics](../../README.md)

**Sub-topics:** [1: Authentication and authorisation basics](../01_auth_basics.md) · [2: Passwords, sessions and cookies](../02_passwords_sessions_cookies.md) · [3: API keys](../03_api_keys.md) · [4: JWT access and refresh tokens](../04_jwt.md) · [5: OAuth 2.0, OpenID Connect and SSO](../05_oauth_and_oidc.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Passwords done properly | [1](../01_auth_basics.md), [2](../02_passwords_sessions_cookies.md) | [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py) | to do |
| Exercise 2 | Sessions in Redis | [2](../02_passwords_sessions_cookies.md) | [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) | to do |
| Exercise 3 | An API with keys | [3](../03_api_keys.md) | [`keys.py`](keys.py), [`api.py`](api.py), [`test_ex3.py`](test_ex3.py) | to do |
| Exercise 4 | Forging tokens | [4](../04_jwt.md) | [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) | to do |
| Bonus | Sign in with a real provider | [5](../05_oauth_and_oidc.md) | [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Passwords done properly

**File:** [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py) · **Sub-topics:** [1](../01_auth_basics.md), [2](../02_passwords_sessions_cookies.md)

Write the registration and login of a small service, and attack them yourself.

**The full task**

```text
1. register(email, password), login(email, password), change_password(user, old, new). Users in SQLite.
2. Argon2id with pwdlib. At least 12 characters, at most 128, refused if it's in a list of 1,000 frequent ones.
3. The same answer and nearly the same duration, whether or not the account exists. Measure 50 attempts each.
4. Ten wrong attempts per account and hour, then a pause. The right password in between resets the counter.
5. Upgrade: users with an old, weaker hash get a new one at the next login, without noticing anything.
6. Tests for everything, including: the password appears neither in the database nor in any log line.
```

**Hints**

- Pass the clock in as an argument, then the test for the pause doesn't have to wait.
- For the log test, pytest has `caplog`.

**Expected result**

- The difference in duration between "account exists" and "doesn't exist" is under 10%.

---

## Exercise 2: Sessions in Redis

**File:** [`ex2.py`](ex2.py), [`test_ex2.py`](test_ex2.py) · **Sub-topics:** [2](../02_passwords_sessions_cookies.md)

Build the login for a website with a session cookie.

**The full task**

```text
1. FastAPI with /login, /me, /logout, /logout-everywhere. The sessions are in Redis, only as a hash.
2. Cookie: HttpOnly, Secure, SameSite=Lax. A new session ID after each login.
3. Expires after 30 minutes without use, and after 12 hours in any case.
4. /sessions shows the user's own devices with the last use, and each one can be ended individually.
5. Tests: expired, logged out, a foreign session ID, two devices, changing the password ends all others.
```

**Hints**

- `fakeredis` is enough for the tests.
- Think about which key you need so that "log out everywhere" doesn't have to search through all sessions.

**Expected result**

- All tests pass, and an extract of the Redis data doesn't let anybody log in.

---

## Exercise 3: An API with keys

**File:** [`keys.py`](keys.py), [`api.py`](api.py), [`test_ex3.py`](test_ex3.py) · **Sub-topics:** [3](../03_api_keys.md)

Give programs access to your chat API, as the big providers do.

**The full task**

```text
1. Create a key: prefix, random part, shown once, saved as a hash. Name, rights, expiry date, last use.
2. Endpoint POST /v1/answer checks the key from the header Authorization: Bearer.
3. Two rights: "answer" and "usage:read". Limits per key: requests per minute and a budget per month in cents.
4. Exchange without an interruption: old and new are valid at the same time for 7 days.
5. A page as text: all keys of a customer with prefix, last use, consumption. Mark those unused for 90 days.
6. Tests: wrong, expired, revoked, without the right, budget used up (which status code each time?).
```

**Hints**

- Search in the database by the hash, not by comparing all of them.
- Compute money in whole cents.

**Expected result**

- Five different errors with a suitable status code and a message that helps the customer.

---

## Exercise 4: Forging tokens

**File:** [`ex4.py`](ex4.py), [`ex4.md`](ex4.md) · **Sub-topics:** [4](../04_jwt.md)

Build a check for JWTs, and try to get past it.

**The full task**

```text
1. create(user) and check(token) with PyJWT, first with HS256 and then with RS256 or ES256.
2. Write 8 attacks as tests: changed content, alg none, expired, wrong audience, wrong issuer, another key,
   exp missing, public key used as an HS256 secret.
3. Write a second, deliberately careless check (only decodes the content). Which attacks get through?
4. Access token 15 minutes, refresh token 30 days with rotation. A refresh token used twice ends the family.
5. Exchange the signing key with kid, without logging anyone out.
6. In ex4.md: for which of your projects would a session be the better choice, and why?
```

**Hints**

- For some attacks, you have to put the token together by hand. That's part of the exercise.
- Some attacks are already refused by the library. Write the test nevertheless.

**Expected result**

- The careful check stops 8 of 8, the careless one hardly any.

---

## Bonus: Sign in with a real provider

**File:** [`bonus.py`](bonus.py), [`bonus.md`](bonus.md) · **Sub-topics:** [5](../05_oauth_and_oidc.md)

Connect an app with a real login by OpenID Connect.

**The full task**

```text
1. Choose a provider with a free tier (Google, GitHub for OAuth, or Keycloak on your own computer).
2. Register an app. Client secret only in .env.
3. Authorization Code Flow with PKCE, state and nonce, written step by step yourself without a finished library.
4. Check the ID token against the public keys of the provider. Then create the user by iss and sub.
5. After that, replace your own steps with a library. Compare: how many lines, and what did you forget?
6. In bonus.md: draw the flow with the real addresses, with the secrets left out.
```

**Hints**

- `http://localhost` is allowed as a redirect address for development with most providers.
- Look at each redirect in the network tab of the browser. You'll recognise each parameter from the notes.

**Expected result**

- You log in with a real account, and a changed `state` is refused.
