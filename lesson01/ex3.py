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

# FIX: strip the role too ("  SQL expert " gave "You are a   SQL expert .")
role = input("Enter your role (e.g. SQL expert): ").strip()
question = input("Enter your question: ").strip()

if not question.endswith("?"):
    question += "?"

# FIX: text starts right after f""" so there's no blank first line inflating the count
prompt = f"""You are a {role}.
Answer in exactly 3 bullet points.

Question: {question}"""

print("\nGenerated Prompt:")
print(prompt)

print(f"Character count: {len(prompt)}")
