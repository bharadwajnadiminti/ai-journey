# Lesson 3 - Ex 3: Prompt builder function
#
# Write  build_prompt(role, question, rules=None)  that returns a prompt string:
#
#   You are a <role>.
#   Rules:
#   - <rule 1>
#   - <rule 2>
#
#   Question: <question>
#
# Requirements:
#   - Strip spaces from role and question; make sure the question ends with "?".
#   - If rules is None or an empty list, leave out the whole "Rules:" section.
#   - Raise a ValueError if the question is empty after stripping.
#
# Test with:
#   build_prompt("SQL expert", "what is a CTE", ["Answer in 3 bullets", "Use simple words"])
#   build_prompt("  data analyst ", "How do joins work?")
#   build_prompt("tutor", "   ")      # should raise ValueError
#
# Hints:
#   - Why rules=None and NOT rules=[] as the default? (Read the lesson part on
#     mutable defaults, then answer in a comment.)
#   - Build the rules part with a for loop, adding one line at a time.
#   - raise ValueError("question must not be empty")

# Write your code below

