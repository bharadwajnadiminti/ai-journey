# Topic 23 - Exercise 3: Find the sources in an answer
#
# What to do:
#   1. The model marks its sources as [1] or [2, 3]. Find all the numbers in an answer, each one once and sorted.
#   2. Report numbers for which there's no document.
#   3. Replace the marks with the file names, for example [hr.pdf].
#   4. Print the answer without any marks and without double spaces.
#
# Hints:
#   - re.sub also accepts a function instead of a text. It receives the match.
#   - First find the bracket with everything in it, and then the numbers inside.
#
# You're done when:
#   - 1, 2 and 5 are found, and 5 is reported as unknown.

documents = {1: "hr.pdf", 2: "faq.pdf", 3: "it.pdf"}
answer = "You get 24 days [1]. Part of it can be moved to the next year [1, 2]. Ask your manager [5]."

# Write your code below
