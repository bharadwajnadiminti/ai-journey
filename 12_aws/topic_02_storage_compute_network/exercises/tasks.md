# Exercises for Topic 2: Storage, compute and network

[All topics](../../README.md)

**Sub-topics:** [4: Amazon S3](../04_amazon_s3.md) · [5: Amazon EC2](../05_amazon_ec2.md) · [6: Amazon VPC](../06_amazon_vpc.md) · [7: AWS Security Groups](../07_security_groups.md) · [8: AWS Secrets Manager](../08_secrets_manager.md) · [9: AWS KMS](../09_aws_kms.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | A document store | [4](../04_amazon_s3.md), [9](../09_aws_kms.md) | [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py) | to do |
| Exercise 2 | A private network | [6](../06_amazon_vpc.md), [7](../07_security_groups.md) | [`network.yaml`](network.yaml), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | A server for two hours | [5](../05_amazon_ec2.md), [7](../07_security_groups.md) | [`userdata.sh`](userdata.sh), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | Secrets with rotation | [8](../08_secrets_manager.md), [9](../09_aws_kms.md) | [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) | to do |
| Bonus | Finding a connection problem | [6](../06_amazon_vpc.md), [7](../07_security_groups.md) | [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: A document store

**File:** [`ex1.py`](ex1.py), [`test_ex1.py`](test_ex1.py) · **Sub-topics:** [4](../04_amazon_s3.md), [9](../09_aws_kms.md)

Build the storage for a document assistant on S3.

**The full task**

```text
1. Create a bucket: public access blocked, versioning on, encryption with a KMS key of your own, bucket key on.
2. upload(tenant, name, content): key tenant/yyyy/mm/id/name, content type, SHA-256 as metadata. No duplicate uploads.
3. An upload directly from the browser with a presigned URL: at most 20 MB, only PDF, valid for 5 minutes.
4. Lifecycle: originals after 90 days into a cheaper class, old versions deleted after 30 days, broken uploads after 7.
5. Delete a file, and get it back.
6. Tests with moto. Then once against the real S3. Clean up at the end, including all versions.
```

**Hints**

- For a limit on the size, you need `generate_presigned_post`, not `generate_presigned_url`.
- A bucket with versions can only be deleted when all versions and delete markers are gone.

**Expected result**

- An upload of 21 MB is refused by S3, without your server being involved.

---

## Exercise 2: A private network

**File:** [`network.yaml`](network.yaml), [`ex2.md`](ex2.md) · **Sub-topics:** [6](../06_amazon_vpc.md), [7](../07_security_groups.md)

Build a VPC for an AI application in which the database can never be reached from the internet.

**The full task**

```text
1. Plan on paper: 10.20.0.0/16, 2 zones, public, private and data subnets each. Calculate the address ranges.
2. Describe it with CloudFormation or CDK. Without a NAT gateway (it costs around 1 dollar or more per day).
3. Security groups: load balancer from the internet on 443, app only from the load balancer, database only from the app.
   Refer to groups, not to addresses.
4. Endpoints: a gateway endpoint for S3 (free). In ex2.md: which ones would Bedrock and Secrets Manager need, and
   what would they cost per month compared with a NAT gateway?
5. Prove with the Reachability Analyzer or by reasoning about each hop: who can reach whom? A table with 12 cases.
6. Delete the stack.
```

**Hints**

- AWS reserves 5 addresses in each subnet.
- Costs arise through NAT gateways, interface endpoints and public IPv4 addresses. Subnets and groups are free.

**Expected result**

- A table in which every "yes" is justified by a route and a rule, and each "no" by what's missing.

---

## Exercise 3: A server for two hours

**File:** [`userdata.sh`](userdata.sh), [`ex3.md`](ex3.md) · **Sub-topics:** [5](../05_amazon_ec2.md), [7](../07_security_groups.md)

Run your chat API on an EC2 instance without opening SSH.

**The full task**

```text
1. A small ARM instance (t4g.small or similar) with an instance role: Bedrock with one model, Session Manager.
2. User data installs Docker and starts your container. Log in with Session Manager, without a key and without port 22.
3. IMDSv2 required. Prove that the program gets its credentials from the role.
4. Restart it, kill the container, fill the disk. What survives, what doesn't?
5. In ex3.md: price per month on demand, with a savings plan, as spot. Compared with 1 million Lambda calls of 2 s.
6. Terminate the instance and check that disk and address are gone as well.
```

**Hints**

- Set an alarm on your phone for the clean-up.
- The log of user data is in `/var/log/cloud-init-output.log`.

**Expected result**

- The API answers, and in the security group, there's no rule for port 22.

---

## Exercise 4: Secrets with rotation

**File:** [`ex4.py`](ex4.py), [`test_ex4.py`](test_ex4.py) · **Sub-topics:** [8](../08_secrets_manager.md), [9](../09_aws_kms.md)

Manage a database password in such a way that it can be exchanged at any time.

**The full task**

```text
1. Save a secret as JSON. Read it with a cache of 5 minutes, with a fresh read after a login error.
2. A role that may read exactly this secret. Prove that a second one is refused.
3. Write the four steps of a rotation function (create, set, test, finish) against a PostgreSQL on your computer.
4. During the rotation, a script logs in once per second. Aim: no errors.
5. Compare with Parameter Store: price, size, rotation. What belongs where?
6. Encrypt 1 MB of data with envelope encryption by hand: data key from KMS, AES-GCM locally.
```

**Hints**

- The version labels AWSCURRENT, AWSPENDING and AWSPREVIOUS are the heart of it.
- Two database users that take turns avoid the short gap.

**Expected result**

- 60 seconds of logging in with a rotation in the middle, and 0 errors.

---

## Bonus: Finding a connection problem

**File:** [`bonus.md`](bonus.md) · **Sub-topics:** [6](../06_amazon_vpc.md), [7](../07_security_groups.md)

Break your network from exercise 2 in seven ways, and have it repaired.

**The full task**

```text
1. Break one thing at a time: route missing, wrong group, network ACL without the way back, endpoint policy,
   DNS in the VPC off, program listens on 127.0.0.1, wrong port.
2. For each: which symptom? Timeout, "connection refused", "name not known", or AccessDenied?
3. Make a decision tree out of it that leads from the symptom to the cause with at most 5 questions.
4. Test the tree with somebody else, or a week later with yourself.
```

**Hints**

- A timeout nearly always means the network. "Refused" means: arrived, but nobody's listening.

**Expected result**

- Seven causes, each one found in under five minutes with your tree.
