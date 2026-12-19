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

def build_prompt(role, question, rules=None):

    # Strip unnecessary spaces
    role = role.strip()
    question = question.strip()

    # Validate question
    if not question:
        raise ValueError("question must not be empty")

    # Ensure question ends with ?
    if not question.endswith("?"):
        question += "?"

    # Start building the prompt
    prompt = f"You are a {role}.\n"

    # Add rules only if rules are provided
    if rules:
        prompt += "Rules:\n"

        # Add each rule one by one
        for rule in rules:
            prompt += f"- {rule}\n"

    # Add the question
    prompt += f"\nQuestion: {question}"

    return prompt


# Test 1
print(build_prompt(
    "SQL expert",
    "what is a CTE",
    ["Answer in 3 bullets", "Use simple words"]
))

# Test 2
print(build_prompt(
    "  data analyst ",
    "How do joins work?"
))

# Test 3
try:
    print(build_prompt("tutor", "   "))
except ValueError as e:
    print("Error:", e)
