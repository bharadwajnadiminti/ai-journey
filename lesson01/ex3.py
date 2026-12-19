# Lesson 1 - Ex 3: Prompt builder
#
# 1. Using input(), ask the user for their role (e.g. "SQL expert")
#    and a question.
# 2. Clean the question: strip extra spaces, and make sure it ends with "?".
# 3. Build a multi-line f-string prompt with:
#      - a role line   (You are a ...)
#      - one rule      (e.g. answer in 3 bullet points)
#      - the question
# 4. Print the prompt and its character count.
#
# Hints:
#   - input() always returns a str.
#   - Look at the .endswith() string method.
#   - Triple quotes (f"""...""") let a string span several lines.

# Write your code below

# 1. Ask the user for their role and question
role = input("Enter your role (e.g. SQL expert): ")
question = input("Enter your question: ")

# 2. Clean the question
question = question.strip()

if not question.endswith("?"):
    question += "?"

# 3. Build a multi-line f-string prompt
prompt = f"""
You are a {role}.
Answer in exactly 3 bullet points.

Question: {question}
"""

# 4. Print the prompt and its character count
print("\nGenerated Prompt:")
print(prompt)

print("Character count:", len(prompt))