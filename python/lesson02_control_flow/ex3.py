# Lesson 2 - Ex 3: Word counter (dicts)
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

words = text.lower().split()

counts = {}
for word in words:
    word = word.strip(".,?")
    counts[word] = counts.get(word, 0) + 1

# FIX (style): word/count say what the loop variables are; key/value are generic
for word, count in counts.items():
    print(f"{word} : {count}")

best_word = ""
best_count = 0

for word, count in counts.items():
    if count > best_count:  # FIX: no space before the colon
        best_count = count
        best_word = word

print(f"Most frequent word: {best_word}")
print(f"Count: {best_count}")
