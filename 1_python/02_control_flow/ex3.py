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

# ---- Solution ----

# Step 1: lower-case everything so "RAG" and "rag" count as the same word,
# then split on whitespace.
words = text.lower().split()

# Step 2: count each word. .get(word, 0) returns 0 the first time we see a word.
counts = {}
for word in words:
    word = word.strip(".,?")                 # drop punctuation at the ends
    counts[word] = counts.get(word, 0) + 1

# Step 3: print every word with its count.
for word, count in counts.items():
    print(f"{word}: {count}")

# Step 4: find the most frequent word with the best-so-far pattern.
best_word = ""
best_count = 0
for word, count in counts.items():
    if count > best_count:
        best_word = word
        best_count = count

print(f"Most frequent word: '{best_word}' ({best_count} times)")

# In real code you'd use collections.Counter(words).most_common(1),
# but writing it by hand is the classic interview version.
