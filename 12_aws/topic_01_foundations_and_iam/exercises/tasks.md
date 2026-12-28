# Exercises for Topic 1: Foundations and access

[All topics](../../README.md)

**Sub-topics:** [1: AWS Global Infrastructure: Regions, Availability Zones and Edge Locations](../01_global_infrastructure.md) · [2: IAM: Users, Roles, Policies and Permissions](../02_iam_fundamentals.md) · [3: Identity-Based vs Resource-Based Policies](../03_iam_policy_types.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | A safe account | [2](../02_iam_fundamentals.md) | [`ex1.md`](ex1.md) | to do |
| Exercise 2 | Choosing a Region with numbers | [1](../01_global_infrastructure.md) | [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | A role with the smallest rights | [2](../02_iam_fundamentals.md), [3](../03_iam_policy_types.md) | [`policy.json`](policy.json), [`trust.json`](trust.json), [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Decide like IAM | [3](../03_iam_policy_types.md) | [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) | to do |
| Bonus | Access between two accounts | [3](../03_iam_policy_types.md), [2](../02_iam_fundamentals.md) | [`bonus.md`](bonus.md), [`trust.json`](trust.json) | to do |

---

## Exercise 1: A safe account

**File:** [`ex1.md`](ex1.md) · **Sub-topics:** [2](../02_iam_fundamentals.md)

Set up your AWS account in such a way that nothing expensive or dangerous can happen by mistake.

**The full task**

```text
1. Protect the root user with MFA, make sure it has no access keys, and don't use it again after that.
2. Set up a daily login with IAM Identity Center or an IAM user with MFA.
3. A budget of 5 dollars with an email at 50, 80 and 100%. Look at where the costs of each service are shown.
4. Log in on the command line without a permanent key. Prove it with aws sts get-caller-identity.
5. In ex1.md: a checklist with 10 points for a new account, without account number and without email address.
```

**Hints**

- `aws configure sso` or `aws login` give you short-lived credentials.
- CloudShell in the browser already has the credentials of your login.

**Expected result**

- `get-caller-identity` shows a role or a user, never root. There's no file with a permanent key on your computer.

---

## Exercise 2: Choosing a Region with numbers

**File:** [`ex2.py`](ex2.py), [`ex2.md`](ex2.md) · **Sub-topics:** [1](../01_global_infrastructure.md)

Decide where an assistant for users in India and Germany should run.

**The full task**

```text
1. Read the list of all Regions with boto3, and print which ones are switched on in your account.
2. Measure from your computer the time for a TCP connection to the endpoint of S3 in 6 Regions, 10 times each. Median.
3. For 3 Regions: which Claude models are available in Bedrock, and through which inference profiles?
4. A table: latency, models, price of one Fargate hour, data protection for users in the EU.
5. In ex2.md: your decision for a) only India, b) only Germany, c) both. What does c) cost in complexity?
```

**Hints**

- `list_foundation_models` and `list_inference_profiles` in the client `bedrock`.
- An inference profile can send requests to other Regions. Check which ones, before you say something about data protection.

**Expected result**

- A decision that you can justify with four numbers.

---

## Exercise 3: A role with the smallest rights

**File:** [`policy.json`](policy.json), [`trust.json`](trust.json), [`ex3.py`](ex3.py) · **Sub-topics:** [2](../02_iam_fundamentals.md), [3](../03_iam_policy_types.md)

Create a role that's only allowed to do what a small RAG program needs.

**The full task**

```text
1. The program reads files under one prefix of a bucket, calls exactly one model, and writes its own logs.
2. Begin with an empty policy. Run the program, read the AccessDenied message, add exactly this one right.
3. Write the trust policy so that only your user (later: only Lambda) can take on the role.
4. Take on the role in Python with STS, and prove: allowed things work, 6 forbidden things don't.
5. Simulate the same cases with simulate_principal_policy, and compare.
```

**Hints**

- The error message names the missing action and the resource.
- `s3:ListBucket` belongs to the bucket, `s3:GetObject` to `bucket/prefix/*`.

**Expected result**

- A policy without a single `*` as the action, and a table with allowed and forbidden cases.

---

## Exercise 4: Decide like IAM

**File:** [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) · **Sub-topics:** [3](../03_iam_policy_types.md)

Program the logic with which AWS decides about a request.

**The full task**

```text
1. decide(action, resource, principal_account, resource_account, identity_policies, resource_policies, scp) -> str
   Result: "allow", "implicit deny" or "explicit deny".
2. Wildcards * and ? in actions and resources. NotAction is not needed.
3. Rules: explicit deny wins. In the same account, one allow is enough. Across accounts, both sides are needed.
   An SCP limits, but never gives rights.
4. At least 15 tests as a table.
5. Compare 5 of the cases with the real simulator.
```

**Hints**

- Draw the order as a flowchart before you write code.

**Expected result**

- All tests pass, and you can explain each case in one sentence.

---

## Bonus: Access between two accounts

**File:** [`bonus.md`](bonus.md), [`trust.json`](trust.json) · **Sub-topics:** [3](../03_iam_policy_types.md), [2](../02_iam_fundamentals.md)

Give a second account (or a second role that plays the part) access to your documents.

**The full task**

```text
1. Way A: bucket policy. Way B: a role that the other account takes on. Build both.
2. Protect way B with an external ID, and explain the confused deputy attack with your own example.
3. Remove one side at a time. Which error message appears where?
4. Look for the access in CloudTrail: who does it show in way A, who in way B?
5. In bonus.md: when do you take which way? Clean everything up at the end.
```

**Hints**

- With only one account, use two roles and think through what would be different between accounts.

**Expected result**

- You can say from the CloudTrail entry which way was taken.
