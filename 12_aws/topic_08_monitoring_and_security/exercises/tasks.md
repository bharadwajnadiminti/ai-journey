# Exercises for Topic 8: Monitoring, security and cost

[All topics](../../README.md)

**Sub-topics:** [33: Amazon CloudWatch, AWS CloudTrail and AWS X-Ray](../33_observability_aws.md) · [34: IAM Security Best Practices, KMS Encryption and AWS WAF](../34_security_hardening.md) · [35: LLM Observability, Logging and Monitoring](../35_llm_observability_aws.md) · [36: Cost Optimisation, Fault Tolerance and Resilience](../36_cost_resilience.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | A dashboard that answers questions | [33](../33_observability_aws.md) | [`metrics.py`](metrics.py), [`dashboard.json`](dashboard.json), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | An audit of your own account | [34](../34_security_hardening.md) | [`audit.py`](audit.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | What did the assistant do last night? | [35](../35_llm_observability_aws.md) | [`tracing.py`](tracing.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | Halving the bill | [36](../36_cost_resilience.md) | [`costs.py`](costs.py), [`ex4.md`](ex4.md) | to do |
| Bonus | When the model is gone | [36](../36_cost_resilience.md), [33](../33_observability_aws.md) | [`resilient.py`](resilient.py), [`test_resilient.py`](test_resilient.py), [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: A dashboard that answers questions

**File:** [`metrics.py`](metrics.py), [`dashboard.json`](dashboard.json), [`ex1.md`](ex1.md) · **Sub-topics:** [33](../33_observability_aws.md)

Make an API observable, so that you find an error in five minutes.

**The full task**

```text
1. Structured logs as JSON with request ID, user (pseudonymised), duration, status.
2. Your own metrics from the logs (EMF): duration, tokens, costs, per endpoint. Watch out for expensive dimensions.
3. A dashboard with at most 8 pictures that answers: is it working? For whom not? Since when? What does it cost?
4. Three alarms that somebody has to react to. For each, a line on what to do.
5. Provoke 4 disturbances. Find each one only with the dashboard and Logs Insights. Stop the time.
6. Find out with CloudTrail who changed a security group.
```

**Hints**

- A user ID as a dimension creates a new metric per user, and a bill to match.
- Set a retention period for each log group. The default is for ever.

**Expected result**

- Four causes found, each in under five minutes.

---

## Exercise 2: An audit of your own account

**File:** [`audit.py`](audit.py), [`ex2.md`](ex2.md) · **Sub-topics:** [34](../34_security_hardening.md)

Write a script that finds the ten most frequent weaknesses.

**The full task**

```text
1. Only reading. Checks: root with keys, users without MFA, keys older than 90 days, policies with *:*,
   buckets without a public access block, unencrypted disks, groups with 0.0.0.0/0 except 80 and 443,
   log groups without a period, roles unused for 90 days, CloudTrail off.
2. Output: finding, resource, severity, and the command for repairing it.
3. Tests with moto: for each check, one good and one bad case.
4. Run it in your account. Repair everything serious.
5. In ex2.md: which of them do Security Hub and IAM Access Analyzer find by themselves, and what do they cost?
```

**Hints**

- Take a role with `SecurityAudit`, not your administrator.
- Go through all Regions. Forgotten things are usually in one that nobody uses.

**Expected result**

- Ten checks, twenty tests, and a second run without a serious finding.

---

## Exercise 3: What did the assistant do last night?

**File:** [`tracing.py`](tracing.py), [`ex3.md`](ex3.md) · **Sub-topics:** [35](../35_llm_observability_aws.md)

Record LLM calls in such a way that a complaint can be cleared up.

**The full task**

```text
1. A trace per question: search, model, tools, with duration, tokens, costs, model, prompt version.
2. Contents only redacted, in their own log group with stricter rights and 14 days.
3. "On Tuesday around 3 p.m., a customer received a wrong answer." Find it in under 3 minutes.
4. An alarm for quality: share of refusals, thumbs down, and a judge on 5% of the answers.
5. The costs per tenant and per function for one day, as a query.
6. Compare: only CloudWatch, or a tool such as Langfuse. What does each one do better?
```

**Hints**

- A request ID that the user sees in an error message saves the search.

**Expected result**

- From the complaint to the exact prompt version and the documents used, without asking the customer.

---

## Exercise 4: Halving the bill

**File:** [`costs.py`](costs.py), [`ex4.md`](ex4.md) · **Sub-topics:** [36](../36_cost_resilience.md)

Take apart the monthly costs of an AI application, and reduce them without anybody noticing.

**The full task**

```text
1. Given: 300,000 questions a month, 6,000 tokens in, 500 out, large model, Fargate, OpenSearch, NAT, logs.
2. A model of the costs in Python, per item and per question.
3. Work through 10 measures: smaller model for simple questions, prompt cache, less context, batch, ARM, spot for
   workers, log periods, endpoints instead of NAT, turn off test systems at night, savings plan.
4. For each: saving, effort, risk. Sorted by saving per effort.
5. Which ones can influence quality? How would you measure that?
6. A budget with an automatic brake: what happens at 80, 100 and 120%?
```

**Hints**

- Look up current prices, and put them in one place in the code.

**Expected result**

- At least 50% less, and you can say which three measures make up most of it.

---

## Bonus: When the model is gone

**File:** [`resilient.py`](resilient.py), [`test_resilient.py`](test_resilient.py), [`bonus.md`](bonus.md) · **Sub-topics:** [36](../36_cost_resilience.md), [33](../33_observability_aws.md)

Build a client for models that copes with everything a provider can throw at it.

**The full task**

```text
1. Repetition with random pauses, a total time budget, circuit breaker, a second model, a cached or simple answer.
2. A stand-in with a script: throttled, slow, error 500, broken stream, wrong format, back to normal after 2 minutes.
3. 1,000 simulated requests: how many good, reduced, failed? p95? Costs of the repetitions?
4. Show with numbers what happens without random pauses, and without a circuit breaker.
5. A text for users for each level. A line in the metrics for each switch.
```

**Hints**

- Never repeat a tool call that changes something without an idempotency key.

**Expected result**

- During a two-minute failure, more than 95% get a usable answer.
