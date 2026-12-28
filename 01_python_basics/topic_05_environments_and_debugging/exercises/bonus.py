# Topic 5 - Bonus: A bug that doesn't crash
#
# The program below compares two prompts on the same five questions. It says that prompt_b is
# clearly better. The team has read the answers and doesn't believe it.
#
# 1. Work out by hand, on paper, what the two scores should be.
# 2. Set a breakpoint with breakpoint(), or in VS Code, and follow the values step by step.
#    Don't use print.
# 3. There are TWO bugs. Describe each one: what did you expect, what did you see?
# 4. Repair them.
# 5. Write a test for each bug that would have found it.
#
# In a comment, write down the commands of the debugger you used (n, s, p, c, ...).

expected = ["24 days", "60 days", "yes", "no", "monday"]
answers = {
    "prompt_a": ["24 days", "60 days", "Yes", "no", "monday"],
    "prompt_b": ["24 days", "30 days", "yes", "no", "friday"],
}


def score_prompt(given, results=[]):
    for answer, right in zip(given, expected):
        results.append(answer == right)
    return sum(results) / len(expected)


scores = {}
for name, given in answers.items():
    scores[name] = score_prompt(given)
best = max(scores.values())
print("scores:", {name: min(1.0, value) for name, value in scores.items()})
print("best:", [name for name in scores if min(1.0, scores[name]) == min(1.0, best)])

# Write your code below
