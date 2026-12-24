# Topic 23 - Exercise 4: Clean text from a PDF
#
# What to do:
#   1. Clean the text: remove the header lines and page numbers, join words that were cut, and turn single line breaks into spaces.
#   2. Paragraphs, with an empty line between them, must be kept.
#   3. Turn the bullet points into lines that begin with "- ".
#   4. Write in a comment one case in which your rules would damage a text.
#
# Hints:
#   - Work in small steps, and print the result after every step.
#   - flags=re.MULTILINE makes ^ and $ work for every line.
#
# You're done when:
#   - The result has 2 paragraphs and 2 bullet points, and "remote" is one word again.

raw = """ACME HANDBOOK 2026
Employees may work re-
motely up to three days
per week.

Page 4 of 80

Please note:
\u2022 Use the VPN
\u2022  Lock your screen
"""

# Write your code below
