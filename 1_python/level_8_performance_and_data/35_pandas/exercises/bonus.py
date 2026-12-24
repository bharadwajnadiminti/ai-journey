# Topic 35 - Bonus: A report for the team
#
# What to do:
#   1. Use data/requests.csv. Write a program that creates a report as Markdown: report.md.
#   2. It contains: the number of requests and the period, a table per model (accuracy, p50, p95, cost), the three weakest combinations of topic and model, and the development per week.
#   3. For every accuracy, state the number of cases, and mark groups with fewer than 20 cases.
#   4. Calculate a bootstrap range for the difference between the two models.
#   5. End with a recommendation of three sentences that somebody without technical knowledge understands.
#
# Hints:
#   - Write a small function that turns a DataFrame into a Markdown table. Then you don't need another library.
#   - dt.to_period("W") groups by week.
#
# You're done when:
#   - Somebody else can make a decision after reading the report, without asking you.

# Write your code below
