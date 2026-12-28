# Topic 2 - Exercise 2: The context manager
#
# class ContextBuilder(budget_total, counter)
#   build(system, tools, passages, history, question) -> (messages, report)
#
# 1. Fixed budgets: answer 1,000, system and tools as large as they are, the rest: 60 percent passages,
#    40 percent history. What one part doesn't use goes to the other.
# 2. Whole passages and whole messages only. The newest messages have priority.
# 3. Tool calls and their results are never separated.
# 4. Older messages are replaced by a summary (function passed in).
# 5. The report says: tokens per part, number left out, and the ids of the passages used.
# 6. If the question alone is too long: a clear error, no silent cutting.
# At least 8 tests, one of them for each rule.

# Write your code below
