# Topic 3 - Exercise 4: Is the data still good?
#
# 1. checks(new_rows, history) -> list[str], where history contains the counts of the last 14 runs:
#      - quantity: less than half or more than double the median
#      - share of rejected rows over 5 percent
#      - duplicate keys
#      - share of empty titles over 1 percent
#      - average length of the body has changed by more than 40 percent
# 2. publish(conn, rows) writes into a new table and only switches over if all checks pass. Until
#    then, the application keeps reading the old one.
# 3. is_fresh(conn, max_age) for a monitoring system: true if the last SUCCESSFUL run isn't older.
# 4. Create three broken deliveries that are recognised by different checks.
# 5. Invent one broken delivery that passes all of your checks. What would find it?

# Write your code below
