# Topic 08 - Exercise 2: Split one file into three
#
# What to do:
#   1. The program below does everything in one file. Split it into prompts.py, costs.py and ex2.py.
#   2. ex2.py only imports and prints. The functions are in the other two files.
#   3. Both modules have a docstring and a small self-test under if __name__ == "__main__".
#   4. Importing the modules must not print anything.
#
# Hints:
#   - All three files are in this folder, so a simple "from costs import cost_of" works.
#
# You're done when:
#   - python ex2.py prints the prompt and the cost, and python costs.py runs only its self-test.

PRICE = 3.0


def build_prompt(question):
    return f"Answer briefly.\n\nQuestion: {question.strip()}"


def cost_of(text):
    return len(text) / 4 * PRICE / 1_000_000


prompt = build_prompt("  What is a vector database? ")
print(prompt)
print(f"${cost_of(prompt):.6f}")

# Write your code below
