# 2: REST design

**[Topic 1: HTTP and FastAPI basics](../README.md#topic-1-http-and-fastapi-basics)** · **Sub-topic 2 of 11** · [All topics](../README.md) · [Exercises for Topic 1](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [1: HTTP methods and status codes](01_http_methods_and_status_codes.md) · **Next:** [3: First FastAPI application](03_fastapi_first_app.md)

---

## Overview

An API is a promise to other developers. As soon as somebody uses it, you can't simply change it any more. **REST** is a collection of conventions with which an API becomes predictable: whoever knows one part can guess the rest.

**After this sub-topic you can**

- divide an application into resources and give them addresses
- return errors in a uniform format
- plan paging, filters and versions
- design an API for an AI assistant
- say when an action doesn't fit into the scheme

**Why an AI Engineer needs it:** AI features are used by web teams, app teams and sometimes by agents. A clean API saves you endless questions. And if an agent uses your API as a tool, clear names and good error messages directly decide whether it succeeds.

## 1. Resources instead of actions

Think first about the **things** in your application, not about functions. The things get addresses with nouns, and the method says what happens with them:

| Less good | REST |
|---|---|
| `POST /createConversation` | `POST /conversations` |
| `GET /getConversation?id=42` | `GET /conversations/42` |
| `POST /deleteConversation` | `DELETE /conversations/42` |
| `GET /getAllMessagesOfConversation?id=42` | `GET /conversations/42/messages` |

The rules behind it:

- Plural and lower case: `/documents`, `/eval-runs`.
- An address with an ID stands for a single thing, and one without for the collection.
- What belongs to something goes below it: `/conversations/42/messages`. More than two levels become unwieldy. Then `/messages/991` is better than `/users/1/conversations/42/messages/991`.
- Settings such as filters and sorting go into the query: `/documents?department=hr&sort=-created_at`.

## 2. The API of an assistant

```mermaid
flowchart LR
    A["/conversations"] --> B["/conversations/{id}"]
    B --> C["/conversations/{id}/messages"]
    D["/messages/{id}/feedback"]
    E["/documents"] --> F["/documents/{id}"]
    G["/eval-runs"] --> H["/eval-runs/{id}"]
```

**How to read this diagram**

Each box is an address, and an arrow leads one level deeper.

1. **`/conversations`** is the collection of all conversations.
2. **`/conversations/{id}`** is one single one of them.
3. **`/conversations/{id}/messages`** are the messages in it. This one belongs underneath, because a message can't exist without its conversation.
4. **`/messages/{id}/feedback`** starts at the top again. You could also hang it under the conversation, but then the address would be very long. The ID of the message is enough.
5. **`/documents` and `/eval-runs`** follow the same pattern.

All the names are **things** in the plural, and never actions. What should happen is said by the method: `GET` reads, `POST` creates, `DELETE` deletes. So somebody who knows one part of your API can guess the rest.

| Request | What happens | Answer |
|---|---|---|
| `POST /v1/conversations` | Start a new conversation | 201 with the ID |
| `GET /v1/conversations?limit=20` | List my own, newest first | 200 |
| `POST /v1/conversations/{id}/messages` | Ask a question | 200 with the answer, or a stream |
| `GET /v1/conversations/{id}/messages` | Show the history | 200 |
| `PUT /v1/messages/{id}/feedback` | Rate, or change the rating | 200 |
| `POST /v1/documents` | Upload a document, processing takes time | 202 with a status |
| `GET /v1/documents/{id}` | Look at the status: `waiting`, `indexed`, `failed` | 200 |
| `DELETE /v1/documents/{id}` | Remove it, including its chunks | 204 |

Two decisions are worth a second look. Feedback is a `PUT`, because each message has at most one rating. Clicking twice sets it twice to the same value. And the document is a 202, because reading and embedding can take minutes, and nobody wants to wait that long for an answer.

## 3. What an answer should look like

```json
{
  "id": "msg_9f3c",
  "conversation_id": "conv_51ab",
  "role": "assistant",
  "content": "Employees get 24 days of paid leave.",
  "sources": [
    {"document_id": "doc_7", "title": "HR policy", "page": 4}
  ],
  "usage": {"input_tokens": 812, "output_tokens": 31},
  "created_at": "2026-05-04T09:00:12Z"
}
```

- Names always in the same style. In Python projects, `snake_case` is usual.
- Points in time as ISO 8601 in UTC, with the `Z` at the end.
- IDs as text. Then you can switch from numbers to UUIDs later without breaking anyone's program. A prefix such as `msg_` shows in a log at once what it is.
- Sources as a list of objects and not as text inside the answer. Then the website can turn them into links.
- Don't return a list directly. `{"items": [...]}` leaves room for `next_cursor` later.

## 4. Errors in one format

If every endpoint reports errors differently, the client needs special code for each one. Agree on one format:

```json
{
  "error": {
    "code": "document_too_large",
    "message": "The file has 48 MB. The limit is 25 MB.",
    "request_id": "req_8f2a"
  }
}
```

- `code` is for programs. It never changes, so clients can react to it.
- `message` is for people. It says what's wrong **and** what would be right.
- `request_id` connects the message with your logs.

There's a standard for this, RFC 9457 ("Problem Details"), with the fields `type`, `title`, `status` and `detail`. Whether you use it or your own format is less important than using the same one everywhere.

Never return the text of an exception to the outside. `psycopg.OperationalError: connection to 10.0.3.7 failed for user admin` tells an attacker the address and the user name. Write the details to the log and return the ID.

## 5. Lists: paging, filters, sorting

A list without a limit works during development and collapses with the first large customer. Every list needs a maximum from the beginning:

```text
GET /v1/conversations?limit=20&cursor=eyJpZCI6IDQxfQ
```

```json
{"items": ["..."], "next_cursor": "eyJpZCI6IDIxfQ"}
```

The client passes the `next_cursor` back in order to get the next page. If it's missing, there are no more. Why this is better than page numbers is explained in [6: Database and pagination](../topic_02_structure_and_data/06_database_and_pagination.md).

## 6. Changing an API without breaking anything

These changes are harmless: a new endpoint, a new **optional** field in the request, a new field in the response.

These ones break programs: removing or renaming a field, changing its type, making an optional field mandatory, or changing the meaning of a value.

For the second kind, you need a new version. The simplest way is in the address: `/v1/...` and `/v2/...`. Both run side by side for a while, the old one is announced as outdated, and you look in the logs to see who still uses it before you switch it off.

For AI features, there's something else. **A new model or a new prompt also changes the behaviour, although the format stays the same.** If somebody has built a process on your answers, that can break it. So announce such changes, note the version of the prompt in the answer or at least in the log, and offer a way to try out the new version beforehand.

## 7. What doesn't fit into the scheme

Not everything is a thing. "Stop this answer" or "check this text for insults" are actions. There are two ways:

- Turn the action into a thing. "Evaluate" becomes `POST /eval-runs`: a run that has a status and a result and that you can look at later. This is often the better model, because long actions need a status anyway.
- Allow a verb at the end: `POST /messages/991/cancel`. Many well-known APIs do this. It's fine if it stays the exception.

REST isn't the only style:

| Style | Idea | Typical use |
|---|---|---|
| REST | Things with addresses | Public and internal web APIs |
| RPC, gRPC | Calling functions, with a strict definition | Fast communication between your own services |
| GraphQL | The client describes exactly which fields it wants | Apps with very different views |
| MCP | Tools and data for AI applications | Connecting agents with systems ([Model Context Protocol](../../09_agents_and_mcp/topic_03_mcp_and_production/08_mcp.md)) |

## How an AI Engineer uses this

An agent gets your API as a tool. It calls `POST /v1/refunds` with `{"amount": "20 EUR"}`. Compare two possible answers:

```json
{"detail": "Bad Request"}
```

```json
{
  "error": {
    "code": "invalid_amount",
    "message": "amount must be a number in cents, for example 2000 for 20.00 EUR. Also send currency."
  }
}
```

With the first one, the model tries variants, or gives up. With the second one, it corrects its call in the next step. The text of your error message is part of the prompt here. The same is true of the descriptions of fields, because they're passed to the model as a description of the tool. [Designing good tools](../../09_agents_and_mcp/topic_01_agent_foundations/03_tools_design.md) goes into this in detail.

And people like it too.

## Common mistakes

- Verbs in the address: `/getUser`, `/doSearch`.
- Lists without a limit.
- Different names for the same thing: `userId` here, `user_id` there, `uid` somewhere else.
- Passing on internal error messages.
- Copying the tables of the database one to one into the API. Then you can't change one without the other.
- Changing something in `v1` that's already being used, "because it's only a small thing".

## Interview questions with answers

**Question 1: Design an API for a document assistant.**

**Answer:** I name the resources first: documents, conversations, messages, feedback. Uploading a document returns 202 and a status, because processing takes time. The client asks for the status or gets a message through a webhook. A question is a `POST` on the messages of a conversation, and the answer can be streamed. Feedback is a `PUT`, because there's one rating per message. Every list has a limit and a cursor. All errors have the same format with a code and a request ID, and the API has a version from the beginning.

**Why it matters:** With this question, interviewers see whether you think of long processes, errors and growth, and not only of the case where everything works.

**Real example:** In a first version, the upload was synchronous. With large PDF files, the connection broke off after 30 seconds, and people uploaded the same file five times.

**Follow-up:** How does the client find out that the document is ready? **Answer:** The simplest way is asking for the status every few seconds. For other servers, a webhook is better, and for a website, a stream with server-sent events.

---

**Question 2: How do you change an API that's already in use?**

**Answer:** Additions are possible at any time. For breaking changes, I introduce a new version, let both run in parallel, inform the users with a date, and observe the use in the logs. Only when nobody uses the old one any more, or the period is over, is it switched off.

**Why it matters:** An API that breaks without warning costs trust, also inside a company.

**Real example:** A field `score` was changed from 0 to 1 into 0 to 100, without a new version. In another team, everything was suddenly "very relevant".

**Follow-up:** What do you do when the behaviour of the model changes, but not the format? **Answer:** I treat it like a release: test with the evaluation, switch over step by step, note the version, and announce it if others depend on the content.

### More questions, short answers

1. **What's a resource?** A thing with an address, for example a conversation.
2. **Why a limit on every list?** Without it, one request can load millions of rows.
3. **What belongs in an error message?** A stable code, an understandable text and a request ID.
4. **When gRPC?** For fast communication between your own services with a strict definition.

## Quick revision

- Nouns in the plural, and the method says what happens.
- One style for names, times and IDs.
- One format for errors: `code`, `message`, `request_id`.
- Every list has a limit and a cursor.
- Long work: 202 and a status.
- Adding is fine. Removing or changing needs a new version.

## Quick self-check

1. Improve `POST /updateDocumentTitle?id=7`.
2. You want to add the field `confidence` to the answer. Do you need a new version?
3. Why should an ID be text and not a number?

<details>
<summary>Answers</summary>

1. `PATCH /documents/7` with `{"title": "..."}`.
2. No. New fields in the response are harmless, as long as clients ignore unknown fields.
3. You can change the kind of ID later, a prefix makes it recognisable, and JavaScript can't represent very large numbers exactly.

</details>

## Resources

- [Microsoft REST API Guidelines](https://github.com/microsoft/api-guidelines): detailed rules with reasons
- [RFC 9457: Problem Details](https://www.rfc-editor.org/rfc/rfc9457): the standard for error messages
- [Stripe API reference](https://docs.stripe.com/api): an API that many consider a model

---

**Practise:** [the exercises for Topic 1](exercises/tasks.md) cover all the sub-topics of HTTP and FastAPI basics.

**Previous:** [1: HTTP methods and status codes](01_http_methods_and_status_codes.md) · **Next:** [3: First FastAPI application](03_fastapi_first_app.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2005_fastapi/topic_01_http_and_rest/02_rest_design.md)*
