# Topic 2 - Exercise 1: The table of rights
#
# 1. Roles: reader, author, admin, auditor. Actions: document:read, document:upload, document:delete,
#    conversation:read, user:invite, usage:read. Think about what each role really needs.
# 2. One function decide(user, action, resource) -> (bool, reason). In it: roles, ownership, tenant, confidentiality.
#    Prohibitions win, without a rule the answer is no.
# 3. A table as a test with at least 25 rows, at least 15 of them with the expected result "no".
# 4. show(user): a readable list of what this person may do, for the support team.
# 5. An agent acts for a user with fixed scopes. Test that it can do less than the user, and never more.

# Write your code below
