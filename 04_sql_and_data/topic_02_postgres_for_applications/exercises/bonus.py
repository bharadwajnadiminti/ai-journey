# Topic 2 - Bonus: Text to SQL, but safe
#
# Use the tables from Topic 1 (setup.sql).
#
# 1. Create the schema reporting with two views: costs_per_day and calls_per_department. No names of
#    users in them!
# 2. Create the user assistant, who may ONLY read these views: no other tables, no writing, a time
#    limit of 3 seconds.
# 3. run_model_sql(sql) -> dict
#      - connects as assistant
#      - returns at most 100 rows, plus a flag that says whether there were more
#      - turns every database error into a short, understandable message for the model
# 4. Test it with these "answers from a model":
#      SELECT * FROM reporting.costs_per_day ORDER BY day DESC LIMIT 7
#      SELECT * FROM users
#      DROP TABLE users
#      SELECT pg_sleep(60)
#      SELECT 1; DELETE FROM users
#      SELECT * FROM reporting.cost_per_day          (typing mistake)
# 5. Which of these cases would you NOT have caught with a check such as sql.startswith("SELECT")?
#
# If you have access to a model, let it create the queries from questions: give it the
# descriptions of the two views, and send errors back once so that it can correct them.

# Write your code below
