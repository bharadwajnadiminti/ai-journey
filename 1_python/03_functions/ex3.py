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

# ---- Solution ----

# Why rules=None and not rules=[]:
# A default value is created ONCE, when the function is defined, and then
# shared by every call. If the default were a list and the function ever
# changed it, the changes would leak into later calls. None is immutable,
# so it's the safe default; we treat "None or empty" as "no rules".


def build_prompt(role: str, question: str, rules: list[str] | None = None) -> str:
    """Build a prompt with a role line, optional rules and the question."""
    # Step 1: clean the inputs.
    role = role.strip()
    question = question.strip()

    # Step 2: refuse an empty question instead of building a useless prompt.
    if not question:
        raise ValueError("question must not be empty")

    # Step 3: make sure the question ends with a question mark.
    if not question.endswith("?"):
        question += "?"

    # Step 4: build the prompt line by line in a list, then join once.
    lines = [f"You are a {role}."]
    if rules:                          # skips both None and []
        lines.append("Rules:")
        for rule in rules:
            lines.append(f"- {rule}")
    lines.append("")                   # blank line before the question
    lines.append(f"Question: {question}")

    return "\n".join(lines)


# Test 1: with rules
print(build_prompt("SQL expert", "what is a CTE", ["Answer in 3 bullets", "Use simple words"]))
print()

# Test 2: no rules, messy spacing in the role
print(build_prompt("  data analyst ", "How do joins work?"))
print()

# Test 3: empty question should raise ValueError.
# try/except (Lesson 4) catches the error so the script keeps running.
try:
    build_prompt("tutor", "   ")
except ValueError as error:
    print(f"Error: {error}")
