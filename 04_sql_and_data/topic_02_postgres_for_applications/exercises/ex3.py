# Topic 2 - Exercise 3: A budget that holds
#
# 1. Table budgets(user_id, used, token_limit) with a CHECK.
# 2. spend_naive(pool, user_id, tokens) -> bool
#      reads the value, checks it in Python and writes it back.
# 3. spend(pool, user_id, tokens) -> bool
#      does it with a single UPDATE ... WHERE ... RETURNING.
# 4. Start 50 threads at the same time that each spend 30 tokens, with a limit of 1000.
#      - Run it with spend_naive, without the CHECK. What's in the table, and how many threads were
#        told "yes"?
#      - Run it with spend.
# 5. Add reserve(...) and settle(...): before the call, the maximum is reserved, and afterwards the
#    difference is given back.
# 6. Simulate a crash between reserve and settle. How do you find the reservation that was left
#    behind? Describe or build a solution.

# Write your code below
