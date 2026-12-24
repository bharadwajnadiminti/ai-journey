# Topic 22 - Exercise 1: Word statistics
#
# What to do:
#   1. Print the 5 most frequent words of the text, without the stop words.
#   2. Upper and lower case and punctuation make no difference.
#   3. Group all the different words by their first letter with a defaultdict, sorted by letter.
#   4. Print what share of all the words the most frequent one has.
#
# Hints:
#   - word.strip(".,!?").lower() cleans a word.
#   - counter.total() is the sum of all counts.
#
# You're done when:
#   - "documents" is in first place with 4.

text = """RAG adds documents to the prompt. The documents come from a search.
The search compares the question with all the documents. Good documents give good answers,
and a bad search gives bad answers."""
stop_words = {"the", "a", "to", "from", "with", "and", "all"}

# Write your code below
