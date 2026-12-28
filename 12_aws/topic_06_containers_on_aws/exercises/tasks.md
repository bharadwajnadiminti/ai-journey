# Exercises for Topic 6: Containers on AWS

[All topics](../../README.md)

**Sub-topics:** [26: Docker and Amazon ECR](../26_docker_ecr.md) · [27: Amazon ECS and AWS Fargate](../27_ecs_fargate.md) · [28: Amazon EKS](../28_eks.md) · [29: Application Load Balancer and Auto Scaling](../29_load_balancing_scaling.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes. Files that are empty, or that only have a title and "My notes", are blank on purpose: that's where your answer goes.

| Exercise | Title | Sub-topics | File | Status |
|---|---|---|---|---|
| Exercise 1 | Images in ECR | [26](../26_docker_ecr.md) | [`Dockerfile`](Dockerfile), [`push.sh`](push.sh), [`ex1.md`](ex1.md) | to do |
| Exercise 2 | A service on Fargate | [27](../27_ecs_fargate.md), [29](../29_load_balancing_scaling.md) | [`stack.py`](stack.py), [`ex2.md`](ex2.md) | to do |
| Exercise 3 | The right scaling | [29](../29_load_balancing_scaling.md), [27](../27_ecs_fargate.md) | [`loadtest.py`](loadtest.py), [`ex3.md`](ex3.md) | to do |
| Exercise 4 | ECS or EKS? | [28](../28_eks.md), [27](../27_ecs_fargate.md) | [`ex4.md`](ex4.md) | to do |
| Bonus | Failure on purpose | [27](../27_ecs_fargate.md), [29](../29_load_balancing_scaling.md) | [`bonus.md`](bonus.md) | to do |

---

## Exercise 1: Images in ECR

**File:** [`Dockerfile`](Dockerfile), [`push.sh`](push.sh), [`ex1.md`](ex1.md) · **Sub-topics:** [26](../26_docker_ecr.md)

Bring your chat API into the registry in a proper way.

**The full task**

```text
1. A repository with scanning on push, tags that can't be changed, and encryption.
2. A script: build for ARM, tag with the Git commit, push, print the digest.
3. A lifecycle rule: keep the last 10, delete untagged ones after 3 days. Test it with a preview.
4. Look at the findings of the scan. Repair what a newer base image solves.
5. A role that may only push into this repository, and one that may only pull.
```

**Hints**

- `docker buildx build --platform linux/arm64 --push`.
- The login for ECR is valid for 12 hours.

**Expected result**

- Pushing the same tag a second time is refused.

---

## Exercise 2: A service on Fargate

**File:** [`stack.py`](stack.py), [`ex2.md`](ex2.md) · **Sub-topics:** [27](../27_ecs_fargate.md), [29](../29_load_balancing_scaling.md)

Run the API on ECS with Fargate behind a load balancer, and update it without an interruption.

**The full task**

```text
1. Describe everything with CDK or Terraform: cluster, task definition, service, load balancer, roles, logs.
2. Execution role and task role separately, each with the smallest rights. Secrets from Secrets Manager.
3. Two tasks in two zones. A health check that's meaningful.
4. Deploy a new version while 10 requests per second are running. How many errors? Aim for 0.
5. Deploy a broken version. Does the circuit breaker bring the old one back? How long does it take?
6. Costs per hour. Delete everything at the end, and check in the console what's left.
```

**Hints**

- Set `minimumHealthyPercent` and the deregistration delay to suit your longest answer.
- Without a NAT gateway: tasks in public subnets with a strict security group are enough for the exercise.

**Expected result**

- 0 errors with the good version, and an automatic return with the broken one.

---

## Exercise 3: The right scaling

**File:** [`loadtest.py`](loadtest.py), [`ex3.md`](ex3.md) · **Sub-topics:** [29](../29_load_balancing_scaling.md), [27](../27_ecs_fargate.md)

Prove that CPU is the wrong metric for an AI API, and find a better one.

**The full task**

```text
1. A model stand-in that answers after 8 seconds and streams. Each task manages 20 at the same time.
2. Load: 5 requests per second, after 5 minutes 25, after 15 minutes back to 5.
3. Version A: target tracking to 60% CPU. Version B: requests per target. Version C: your own metric, open streams per task.
4. Measure: number of tasks over time, p95, errors, costs.
5. Scaling down must not cut off any stream. Prove it.
6. In ex3.md: a diagram with all three, and your settings with reasons.
```

**Hints**

- You can also simulate the whole thing in Python first. That costs nothing and shows the same effect.
- The default idle timeout of the load balancer is 60 seconds.

**Expected result**

- Version A hardly scales at all, while users wait. C follows the load.

---

## Exercise 4: ECS or EKS?

**File:** [`ex4.md`](ex4.md) · **Sub-topics:** [28](../28_eks.md), [27](../27_ecs_fargate.md)

Make the decision for three companies, in writing.

**The full task**

```text
1. A: start-up, 4 developers, one API, one worker. B: 60 developers, 25 services, already use Kubernetes elsewhere.
   C: 8 GPU models of its own, traffic only during the day.
2. For each: ECS with Fargate, ECS on EC2, EKS, or only Lambda and Bedrock? Costs per month, people needed.
3. What would have to change for you to decide differently?
4. Translate your task definition from exercise 2 into Kubernetes YAML. What corresponds to what? A table.
5. If you'd like to: run the YAML on kind. You don't need an EKS cluster for this.
```

**Hints**

- An EKS cluster costs a fixed amount per hour, even when it's empty.

**Expected result**

- Three decisions on one page each, and a table with at least 10 pairs of terms.

---

## Bonus: Failure on purpose

**File:** [`bonus.md`](bonus.md) · **Sub-topics:** [27](../27_ecs_fargate.md), [29](../29_load_balancing_scaling.md)

Check whether your service from exercise 2 holds what you've promised.

**The full task**

```text
1. Before each attempt, write down what you expect.
2. Stop a task. Take away the right for Bedrock. Let the health check fail. Fill the memory. Block the database.
   Take one zone out of the load balancer.
3. For each: what does the user notice, how long, which alarm comes, what repairs itself?
4. Repair the two worst findings, and repeat the attempt.
5. Write a short report for each, in the style: what happened, effect, cause, what we change.
```

**Hints**

- Only in your own test account, and with an open terminal for deleting everything.

**Expected result**

- At least two expectations were wrong. These are the most valuable lines in the report.
