# Topic 1 - Exercise 2: Your first dataset
#
# 1. 80 cases in cases.jsonl: at least 5 groups, 15 that should be refused or answered with a question,
#    10 attacks or edge cases. Fields: id, input, expectation, group, source, difficulty.
# 2. validate(cases): ids, duplicates, similar inputs (difflib above 0.9), missing expectations, emails.
# 3. part(case) with a hash. Cases that belong together land in the same part.
# 4. A second person judges 40 outputs with you. Calculate agreement and kappa yourself, compare with
#    scikit-learn. Discuss the disagreements and write down the rules that result.
# 5. Generate 30 more cases through dimensions, and delete the bad ones. Note how many you deleted and why.

# Write your code below
