# Topic 1 - Bonus: A small eval framework
#
# 1. python -m evals run --config v1.toml: runs all cases in parallel (limit adjustable), saves every result as
#    JSONL with the fingerprint of the configuration.
# 2. Checks are functions with a decorator @check("name"), either code or a judge. A case names those that apply.
# 3. python -m evals compare v1 v2: a table per check and group, repaired, broken, p-value, cost, p95.
# 4. An HTML page without a framework: question, old answer and new answer side by side, filter by "broken".
# 5. Errors of the network are repeated, counted separately, and never count as wrong.
# 6. Tests with a fake model.

# Write your code below
