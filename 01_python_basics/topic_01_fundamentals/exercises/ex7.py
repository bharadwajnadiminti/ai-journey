# Topic 1 - Exercise 7: Word counter (dicts)
#
# Counting words is the idea behind bag-of-words and keyword search,
# which hybrid search in RAG still uses today.
#
#   1. Lower-case the text and split it into words.
#   2. Remove the punctuation . , ? from each word.
#   3. Build a dict  {word: count}.
#   4. Print each word and its count.
#   5. Print the most frequent word and how many times it appears.
#
# Hints:
#   - word.strip(".,?") removes those characters from both ends.
#   - counts.get(word, 0) returns 0 when the word isn't in the dict yet.
#   - For step 5, keep track of best_word and best_count while you loop
#     over counts.items().

text = "RAG retrieves documents. The model reads the documents, then the model answers. Is RAG better than fine-tuning?"

# Write your code below
