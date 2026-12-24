# Topic 35 - Exercise 4: What got worse?
#
# What to do:
#   1. Both runs contain the same questions. Put them side by side with a merge.
#   2. Print the accuracy of both runs.
#   3. Print the questions that were right before and are wrong now, and the other way round.
#   4. Which topic has lost the most? Print it with the number of questions.
#   5. Save the ones that got worse as JSONL.
#
# Hints:
#   - merge(..., on="question", suffixes=("_old", "_new"))
#   - Four cases: right and right, right and wrong, wrong and right, wrong and wrong. pd.crosstab shows them.
#
# You're done when:
#   - Both runs have the same accuracy, and 2 questions still got worse. Write in a comment what you learn from this.

import pandas as pd

old = pd.DataFrame({
    "question": ["q1", "q2", "q3", "q4", "q5", "q6"],
    "topic": ["leave", "leave", "vpn", "vpn", "salary", "salary"],
    "correct": [True, True, False, False, True, False],
})
new = pd.DataFrame({
    "question": ["q1", "q2", "q3", "q4", "q5", "q6"],
    "correct": [False, False, True, True, True, False],
})

# Write your code below
