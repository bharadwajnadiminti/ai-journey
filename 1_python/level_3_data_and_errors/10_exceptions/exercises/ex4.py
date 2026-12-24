# Topic 10 - Exercise 4: Check settings at the start
#
# What to do:
#   1. Write check_settings(settings). It raises a ValueError if something is wrong.
#   2. Rules: model is a text that isn't empty, temperature is between 0 and 2, max_tokens is a whole number above 0.
#   3. The message names the setting, the rule and the value that was found.
#   4. Collect ALL the problems and report them together, not only the first one.
#   5. Check the three settings below.
#
# Hints:
#   - Build a list of problems, and raise at the end if it isn't empty.
#   - isinstance(True, int) is True in Python! Think about whether you want to allow that.
#
# You're done when:
#   - The second one reports three problems in one message, and the third one reports a missing setting without a KeyError.

good = {"model": "small", "temperature": 0.2, "max_tokens": 500}
bad = {"model": " ", "temperature": 3.5, "max_tokens": -1}
incomplete = {"model": "small", "temperature": 0.2}

# Write your code below
