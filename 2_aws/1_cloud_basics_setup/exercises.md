# AWS Topic 1: Exercises

Four exercises and a bonus. Tick each box as you go, then reply in the thread with the answers asked for.
**Mask your account ID** like `1234XXXXXXXX`, and never paste passwords, MFA codes, keys or card details.

## Exercise 1: Concepts (answer in your own words, in the thread)
1. Region vs Availability Zone vs data centre vs edge location. One line each, with a real Indian Region code.
2. Explain the shared responsibility model with one example from each side, using Bedrock or S3.
3. IaaS vs serverless: why does this track use Lambda more than EC2? Give one case where EC2 would be the better choice.
4. Pilot light vs warm standby: what's the difference, and which one gives the lower RTO?

## Exercise 2: Create and secure the account (Practical 1)
- [ ] Account created on the **Free plan**
- [ ] Root user has **MFA** on (signed out and back in to test it)
- [ ] **Zero spend budget** created, Cost Explorer opened once
- [ ] IAM access to billing turned on
- [ ] IAM Identity Center enabled, admin user created **with MFA**, `AdministratorAccess` assigned
- [ ] Logged in to the console through the access portal, not as root

Tell me: which plan you chose, which Region Identity Center is in, and whether the zero-spend budget email arrived.
Also from Practical 2: what does the Region selector show when you're in the IAM console, and is Hyderabad enabled or disabled in your account?

## Exercise 3: AWS CLI (Practical 3)
- [ ] `aws --version` works
- [ ] `aws configure sso` done, profile named `learn`
- [ ] `aws sso login --profile learn` works

Run these and paste the output (account ID masked):
```powershell
aws sts get-caller-identity --profile learn

aws ec2 describe-regions --all-regions --profile learn `
    --query "Regions[*].[RegionName,OptInStatus]" --output table

aws ec2 describe-availability-zones --region ap-south-1 --profile learn `
    --query "AvailabilityZones[*].[ZoneName,ZoneId,State]" --output table
```
Then answer:
1. In the `Arn`, which part shows you're using a temporary role?
2. How many Regions show `not-opted-in` for you?
3. Which zone ID does your `ap-south-1a` map to?

## Exercise 4: boto3 (`ex5_whoami.py`)
Open `ex5_whoami.py`, complete it, run it and paste the output (masked).

## Bonus
Open `C:\Users\bhara\.aws\config` in VS Code (read it, don't change it).
1. Which lines came from your answers to `aws configure sso`?
2. Why is it safe that this file has no passwords or keys? Where does the login token live instead, and what happens to it after a few hours?

## After the exercises
Answer **Interview Question 1** from Part 5 of `notes.md` in the thread. I'll score it out of 10.
