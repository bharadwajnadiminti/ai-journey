# Topic 01 - Exercise 2: Settings that arrive as text
#
# What to do:
#   1. The four values below arrive as text, as they would from environment variables.
#   2. Convert each one to the right type: str, float, int, bool.
#   3. Print each value together with its type.
#   4. Show in a comment why bool(raw_stream) gives the wrong answer.
#
# Hints:
#   - type(x).__name__ gives the name of a type as text.
#   - For the boolean, compare the text: raw_stream.lower() == "true".
#
# You're done when:
#   - The output shows str, float, int and bool, and stream is False.

raw_model = "small-model"
raw_temperature = "0.2"
raw_max_tokens = "500"
raw_stream = "False"

# Write your code below
