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

# ---- Solution ----

# Step 1: read both inputs and clean them straight away.
# input() always returns a str, and users often type extra spaces.
role = input("Enter your role (e.g. SQL expert): ").strip()
question = input("Enter your question: ").strip()

# Step 2: make sure the question ends with a question mark.
if not question.endswith("?"):
    question += "?"

# Step 3: build the prompt. The text starts on the same line as f"""
# so there's no empty first line.
prompt = f"""You are a {role}.
Answer in exactly 3 bullet points.

Question: {question}"""

# Step 4: show the prompt and its size.
print("\nGenerated prompt:")
print(prompt)
print(f"Character count: {len(prompt)}")
