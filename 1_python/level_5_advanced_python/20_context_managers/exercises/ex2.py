# Topic 20 - Exercise 2: Environment variables for a moment
#
# What to do:
#   1. Write temporary_env(**values). It sets environment variables for the duration of the block and restores the old state afterwards.
#   2. Variables that didn't exist before must not exist afterwards either.
#   3. It also works if there's an error in the block.
#   4. Show all three cases.
#
# Hints:
#   - os.environ.get(name) returns None if the variable doesn't exist.
#   - os.environ.pop(name, None) removes it without an error.
#
# You're done when:
#   - After the block, LLM_MODEL has its old value again and LLM_DEBUG doesn't exist.

import os

os.environ["LLM_MODEL"] = "small"
os.environ.pop("LLM_DEBUG", None)

# Write your code below
