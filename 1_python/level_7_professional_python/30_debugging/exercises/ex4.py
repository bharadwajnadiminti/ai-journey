# Topic 30 - Exercise 4: Why is the answer wrong?
#
# What to do:
#   1. The small RAG application below gives a wrong answer to every question. There are three independent bugs in it.
#   2. Go through it from front to back with the table from the notes: is it in the documents, was it found, is it in the prompt, was it used?
#   3. Write down for each bug how you found it.
#   4. Repair them one at a time, and write a test for each.
#
# Hints:
#   - Print the complete prompt first.
#
# You're done when:
#   - answer("How many days of leave?") contains "24", and your three tests fail with the old code.

DOCS = {
    "hr.txt": "Employees get 24 days of leave per year.",
    "it.txt": "Use the VPN when working remotely.",
}


def words(text):
    return set(text.split())


def search(question):
    scores = {name: len(words(question) & words(text)) for name, text in DOCS.items()}
    return min(scores, key=scores.get)


def build_prompt(question, name):
    context = DOCS[name][:12]
    return "Context: {context}\nQuestion: " + question


def fake_model(prompt):
    context = prompt.split("\n")[0]
    return context.removeprefix("Context: ")


def answer(question):
    return fake_model(build_prompt(question, search(question)))


print(answer("How many days of leave?"))

# Write your code below
