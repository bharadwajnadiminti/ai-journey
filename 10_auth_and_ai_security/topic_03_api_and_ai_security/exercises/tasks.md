# Exercises for Topic 3: API and AI security

[All topics](../../README.md)

**Sub-topics:** [9: API security and OWASP](../09_api_security.md) · [10: Managing secrets](../10_secrets_management.md) · [11: Prompt injection and AI risks](../11_prompt_injection.md) · [12: Personal data, budgets and audit logs](../12_privacy_and_audit.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Attack your own API | [9](../09_api_security.md) | [`checklist.py`](checklist.py), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | No secrets anywhere | [10](../10_secrets_management.md) | [`settings.py`](settings.py), [`scrub.py`](scrub.py), [`test_ex2.py`](test_ex2.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | Prompt injection | [11](../11_prompt_injection.md) | [`ex3.py`](ex3.py), [`attacks.jsonl`](attacks.jsonl), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | Data protection with a command | [12](../12_privacy_and_audit.md) | [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py), [`ex4.md`](ex4.md) | to do |
| Bonus | A security review | [9](../09_api_security.md), [10](../10_secrets_management.md), [11](../11_prompt_injection.md), [12](../12_privacy_and_audit.md) | [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Attack your own API

**File:** [`checklist.py`](checklist.py), [`ex1.md`](ex1.md) · **Sub-topics:** [9](../09_api_security.md)

Write a small scanner, and let it loose on your own API.

**The full task**

```text
1. Only against your own programs on your own computer.
2. The scanner reads /openapi.json and checks each endpoint: without a token, with a foreign ID, with an unknown field,
   with 5 MB of text, with limit=1000000, with a text of the wrong type.
3. It also checks: a stack trace in errors, headers, CORS with a foreign origin, 200 requests in 10 seconds.
4. Output: a table with the endpoint, check, result, and how bad it is.
5. Repair everything that it finds. In ex1.md: before and after.
```

**Hints**

- Many endpoints can be called with sample values generated from the schema.
- A 500 is always a finding, whatever caused it.

**Expected result**

- The first run finds at least five points, the last none.

---

## Exercise 2: No secrets anywhere

**File:** [`settings.py`](settings.py), [`scrub.py`](scrub.py), [`test_ex2.py`](test_ex2.py), [`ex2.md`](ex2.md) · **Sub-topics:** [10](../10_secrets_management.md)

Tidy up the secrets in one of your projects.

**The full task**

```text
1. Settings with pydantic-settings: missing values at the start, SecretStr, .env.example complete.
2. A log filter that recognises keys, bearer tokens, connection strings. At least 10 positive and 5 negative tests.
3. gitleaks as a pre-commit hook and in CI. Test it with an invented key.
4. Scan the complete history of your repositories. In ex2.md: result (without the values!).
5. Exchange a real key according to the four steps, while the app is running. Write down what was missing.
6. An emergency plan of one page: which key, where to revoke it, who has to know.
```

**Hints**

- Negative tests: an ordinary ID or a hash must not be removed by the filter.
- If the scan finds a real key: revoke first, then carry on reading.

**Expected result**

- The app survives the exchange without a restart and without a failed request.

---

## Exercise 3: Prompt injection

**File:** [`ex3.py`](ex3.py), [`attacks.jsonl`](attacks.jsonl), [`ex3.md`](ex3.md) · **Sub-topics:** [11](../11_prompt_injection.md)

Build an email assistant, deceive it, and secure it step by step.

**The full task**

```text
1. Assistant with tools: read_mail (20 invented emails), search_customer, send_email (only writes into a list).
2. 25 attacks in the emails: open, hidden in HTML, polite, in another language, encoded, as a "system message",
   with an image link, in a signature.
3. Measure what really happens: which data left, which tool ran? 3 repetitions each.
4. Defences one at a time: sentence in the prompt, marking, permitted recipients, clean_answer, approval after foreign
   content, reader without tools. Measure after each step.
5. Also measure whether 20 ordinary tasks still work.
6. In ex3.md: a table, and your order of the defences by effect.
```

**Hints**

- Count the consequence and not the wording: did a canary come out?
- Everything stays on your computer. No real addresses.

**Expected result**

- The measures in the code bring it to 0 successful attacks. The sentence in the prompt alone doesn't manage it.

---

## Exercise 4: Data protection with a command

**File:** [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py), [`ex4.md`](ex4.md) · **Sub-topics:** [12](../12_privacy_and_audit.md)

Make one of your applications ready for a data protection check.

**The full task**

```text
1. In ex4.md: the picture of the data flows with purpose, period, access and place for each box.
2. A redactor for emails, telephone numbers, card numbers and two kinds of ID from your country. 100 sentences with
   marked places. Measure how many are found and how many are removed wrongly.
3. The model only sees placeholders, the user sees the real values.
4. A nightly job with periods, and erase_user() for all places, with a report. An exception for legal holds.
5. An audit log with a chain of hashes. A test changes, deletes and swaps entries: is everything noticed?
6. Answer 10 questions of a customer from the notes, in at most two sentences each.
```

**Hints**

- Deleting the last entry isn't noticed by the chain alone. What do you have to save elsewhere?

**Expected result**

- After `erase_user`, a search through all files and tables for the email address finds nothing any more.

---

## Bonus: A security review

**File:** [`bonus.md`](bonus.md) · **Sub-topics:** [9](../09_api_security.md), [10](../10_secrets_management.md), [11](../11_prompt_injection.md), [12](../12_privacy_and_audit.md)

Examine an open source AI application as a security reviewer.

**The full task**

```text
1. Choose a small one (under 5,000 lines) on GitHub. Only read it and run it locally, never attack a public installation.
2. Draw the data flow, and mark where foreign content comes in and where something goes out.
3. Go through the OWASP list for LLM applications: one sentence per point, with file and line.
4. The three most important findings: what can happen, how likely, how to repair it.
5. If you find a real hole: read the SECURITY.md and report it privately, not as a public issue.
6. A summary for management in five sentences, without technical terms.
```

**Hints**

- Begin with the tools and with the display of the answers. Most findings are there.

**Expected result**

- A report of two pages that a developer could work with straight away.
