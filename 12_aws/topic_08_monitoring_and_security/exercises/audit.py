# Topic 8 - Exercise 2: An audit of your own account
#
# 1. Only reading. Checks: root with keys, users without MFA, keys older than 90 days, policies with *:*,
#    buckets without a public access block, unencrypted disks, groups with 0.0.0.0/0 except 80 and 443,
#    log groups without a period, roles unused for 90 days, CloudTrail off.
# 2. Output: finding, resource, severity, and the command for repairing it.
# 3. Tests with moto: for each check, one good and one bad case.
# 4. Run it in your account. Repair everything serious.
# 5. In ex2.md: which of them do Security Hub and IAM Access Analyzer find by themselves, and what do they cost?

# Write your code below
