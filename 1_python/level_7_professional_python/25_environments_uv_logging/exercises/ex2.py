# Topic 25 - Exercise 2: Choose the right level
#
# What to do:
#   1. Write one log call for each of the ten events, with the level that suits it.
#   2. Set up logging so that only WARNING and above appears in the terminal, but everything goes to the file app.log.
#   3. In a comment, explain two decisions that you weren't sure about.
#
# Hints:
#   - One logger, two handlers: a StreamHandler and a FileHandler, each with its own level.
#   - The logger itself has to be set to DEBUG, otherwise nothing gets as far as the file.
#
# You're done when:
#   - The file has 10 lines, and the terminal shows only the important ones.

events = [
    "the program has started",
    "found 5 documents for the question",
    "the complete list of similarity scores",
    "the model didn't answer within 30 seconds, second attempt",
    "all three attempts have failed",
    "80 percent of the daily budget is used up",
    "the database can't be reached at the start",
    "an unknown field in the settings is ignored",
    "the question was answered in 1.3 seconds",
    "a user asked an empty question",
]

# Write your code below
