# Authentication, authorisation and AI security

**Subject 10 of 17** · [All subjects](../README.md)

Protects the applications built so far.

## Topics

| Topic | Sub-topics | Exercises |
|---|---|---|
| [1. Authentication: who are you?](#topic-1-authentication-who-are-you) | 1 to 5 | [5 exercises](topic_01_authentication/exercises/tasks.md) |
| [2. Authorisation: what may you do?](#topic-2-authorisation-what-may-you-do) | 6 to 8 | [5 exercises](topic_02_authorization/exercises/tasks.md) |
| [3. API and AI security](#topic-3-api-and-ai-security) | 9 to 12 | [5 exercises](topic_03_api_and_ai_security/exercises/tasks.md) |

## Topic 1: Authentication: who are you?

| Sub-topic | What's inside | First round |
|---|---|---|
| [1. Authentication and authorisation basics](topic_01_authentication/01_auth_basics.md) | Who you are and what you may do, HTTPS, factors, a map of the methods | core |
| [2. Passwords, sessions and cookies](topic_01_authentication/02_passwords_sessions_cookies.md) | Hashing with Argon2, login, session cookies, CSRF, MFA | later |
| [3. API keys](topic_01_authentication/03_api_keys.md) | Creating, storing, checking and rotating keys, when they are enough | core |
| [4. JWT access and refresh tokens](topic_01_authentication/04_jwt.md) | Structure, signing, checking, expiry, refresh, logout | core |
| [5. OAuth 2.0, OpenID Connect and SSO](topic_01_authentication/05_oauth_and_oidc.md) | Authorization code with PKCE, client credentials, Login with Google, SSO | later |

**Exercises:** [tasks for Authentication: who are you?](topic_01_authentication/exercises/tasks.md)

## Topic 2: Authorisation: what may you do?

| Sub-topic | What's inside | First round |
|---|---|---|
| [6. Roles, attributes and scopes](topic_02_authorization/06_rbac_abac_scopes.md) | RBAC, ABAC, scopes, checking ownership, least privilege | core |
| [7. Separating customers](topic_02_authorization/07_multi_tenant_isolation.md) | Tenant IDs, row-level security, vector search, caches, tests | later |
| [8. Login and roles in FastAPI](topic_02_authorization/08_fastapi_auth_project.md) | A complete example with password login, JWT, roles and tests | later |

**Exercises:** [tasks for Authorisation: what may you do?](topic_02_authorization/exercises/tasks.md)

## Topic 3: API and AI security

| Sub-topic | What's inside | First round |
|---|---|---|
| [9. API security and OWASP](topic_03_api_and_ai_security/09_api_security.md) | TLS, CORS, rate limits, input checks, OWASP API Top 10 | later |
| [10. Managing secrets](topic_03_api_and_ai_security/10_secrets_management.md) | .env, secret stores, rotation, leaks, LLM keys | core |
| [11. Prompt injection and AI risks](topic_03_api_and_ai_security/11_prompt_injection.md) | Direct and indirect attacks, data theft, layers of defence, OWASP Top 10 for LLMs | core |
| [12. Personal data, budgets and audit logs](topic_03_api_and_ai_security/12_privacy_and_audit.md) | Redaction, retention, limits per user, audit log, rules for AI | later |

**Exercises:** [tasks for API and AI security](topic_03_api_and_ai_security/exercises/tasks.md)
