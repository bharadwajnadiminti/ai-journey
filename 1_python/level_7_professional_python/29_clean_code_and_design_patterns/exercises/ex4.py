# Topic 29 - Exercise 4: Exchange the rule
#
# What to do:
#   1. The function below has a chain of if for each way of cutting a text. Rewrite it with the strategy pattern: every way is its own function.
#   2. A dict connects names and functions. A new way is a new entry, and nothing else changes.
#   3. Add a third way: by_paragraph (at empty lines).
#   4. An unknown name gives an error that lists the available ones.
#   5. Show with asserts that the old two ways give the same result as before.
#
# Hints:
#   - You know the dict of functions from the tools of an agent.
#
# You're done when:
#   - split itself has no if left for the individual ways.

def split(text, how):
    if how == "sentence":
        parts = text.replace("! ", ". ").split(". ")
        return [p.strip(" .") for p in parts if p.strip(" .")]
    elif how == "words":
        words = text.split()
        result = []
        for i in range(0, len(words), 5):
            result.append(" ".join(words[i:i + 5]))
        return result

# Write your code below
