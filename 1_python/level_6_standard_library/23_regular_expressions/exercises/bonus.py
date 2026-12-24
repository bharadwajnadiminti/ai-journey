# Topic 23 - Bonus: A small tokenizer
#
# What to do:
#   1. Cut a mathematical expression such as "3.5 * (tokens + 20)" into parts: numbers, names, operators and brackets.
#   2. Each part is returned as a pair: (kind, text).
#   3. Unknown characters raise a ValueError with their position.
#   4. Add support for text in quotation marks.
#
# Hints:
#   - One pattern with a named group for each kind, connected with |. match.lastgroup tells you which one it was.
#   - Go through the text with pattern.match(text, position), so that you notice gaps.
#
# You're done when:
#   - "3 $ 4" gives an error that names position 2.

# Write your code below
