# Topic 2 - Exercise 2: Approval across two days
#
# 1. policy(tool, args, user) as pure code: allow, ask, deny. At least 12 tests, including unknown tools.
# 2. A small API: start a case, list of open approvals, decide (approve, change, reject with a reason).
# 3. The state is saved. Restart the server between asking and deciding.
# 4. Exactly the approved arguments are carried out, once, even with two clicks at the same time. Nobody approves
#    their own case. After 24 hours, an approval expires.
# 5. The rejected case goes back to the agent, which reads the reason and suggests something else.

# Write your code below
