# Topic 1 - Exercise 1: A document pipeline with generators (yield, pipelines, batches)
#
# Write four generator functions. None of them may build a full list of all documents.
#
#   1. clean(lines)                   strips each line, and skips empty ones and comments
#                                     (lines that start with #)
#   2. without_duplicates(lines)      passes each text on only the first time it appears
#                                     (compare in lower case, but pass on the original text)
#   3. split_words(lines, size)       cuts each text into chunks of `size` words, joined with spaces
#   4. batch_by_words(chunks, limit)  groups chunks into lists. All the chunks of one list together
#                                     have at most `limit` words, because an embedding API only
#                                     accepts so much text per request.
#
# Then:
#   1. Connect all four:
#      batch_by_words(split_words(without_duplicates(clean(raw_lines)), 5), 12)
#      Loop over it and print each batch with its number, starting at 1.
#   2. Print the total number of chunks. Careful: the generator from step 1 is used up.
#      Explain in a comment what you did about that.
#   3. Prove that it's lazy: write a generator endless() that yields "doc 0", "doc 1", ...
#      forever (while True). Send it through batch_by_words(..., 4) and print only the first
#      two batches with next(). If your program hangs, one of your functions isn't lazy.
#   4. Compare sys.getsizeof() of a list comprehension and a generator expression over
#      range(100_000). Print both with a label.
#
# Hints:
#   - For without_duplicates, keep a set of what you've already seen.
#   - For split_words: words = text.split(), then range(0, len(words), size).
#   - For batch_by_words, remember the chunks of the current batch and how many words they have.
#     Before you add a chunk, check whether it still fits.
#   - The last batch comes after the for loop.

raw_lines = [
    "# exported on 3 December",
    "  Employees get 24 days of paid leave per year.  ",
    "",
    "Use the VPN when working remotely from any public network.",
    "employees get 24 days of paid leave per year.",
    "   ",
    "The notice period is 60 days for all employees after probation.",
]

# Write your code below
