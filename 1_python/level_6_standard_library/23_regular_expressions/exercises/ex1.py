# Topic 23 - Exercise 1: Extend the redaction
#
# What to do:
#   1. Write redact(text), which replaces e-mail addresses with [EMAIL] and phone numbers with ten digits with [PHONE].
#   2. Add Indian PAN numbers (5 letters, 4 digits, 1 letter) as [PAN], and dates such as 22/12/2026 as [DATE].
#   3. Write at least 6 test cases as pairs of input and expected output. In 2 of them, NOTHING may be replaced.
#   4. Print for each case whether it's right.
#
# Hints:
#   - \b at both ends prevents matches in the middle of a longer number.
#   - In what order do the rules have to run so that they don't disturb each other?
#
# You're done when:
#   - All 6 cases are right, including an order number with 12 digits that stays as it is.

import re

cases = [
    ("Write to asha@example.com", "Write to [EMAIL]"),
    ("Order 123456789012 is late", "Order 123456789012 is late"),
]

# Write your code below
