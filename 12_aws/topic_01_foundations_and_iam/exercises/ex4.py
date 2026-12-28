# Topic 1 - Exercise 4: Decide like IAM
#
# 1. decide(action, resource, principal_account, resource_account, identity_policies, resource_policies, scp) -> str
#    Result: "allow", "implicit deny" or "explicit deny".
# 2. Wildcards * and ? in actions and resources. NotAction is not needed.
# 3. Rules: explicit deny wins. In the same account, one allow is enough. Across accounts, both sides are needed.
#    An SCP limits, but never gives rights.
# 4. At least 15 tests as a table.
# 5. Compare 5 of the cases with the real simulator.

# Write your code below
