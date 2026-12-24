# Topic 18 - Exercise 1: A document pipeline with generators (yield, pipelines, batches)
#
# Write four generator functions. None of them may build a full list of all documents.
#
#   1. clean(lines)               strips each line and skips empty ones
#   2. without_duplicates(lines)  passes each text on only the first time it appears
#                                 (compare in lower case, but pass on the original text)
#   3. split_words(lines, size)   cuts each text into chunks of `size` words, joined with spaces
#   4. batched(items, size)       groups items into lists of `size`, including the leftover
#
# Then:
#   1. Connect all four:  batched(split_words(without_duplicates(clean(raw_lines)), 5), 3)
#      Loop over it and print each batch with its number, starting at 1.
#   2. Print the total number of chunks. Careful: the generator from step 1 is used up.
#      Explain in a comment what you did about that.
#   3. Prove that it's lazy: write a generator endless() that yields "doc 0", "doc 1", ...
#      forever (while True). Send it through batched(..., 2) and print only the first two
#      batches with next(). If your program hangs, one of your functions isn't lazy.
#   4. Compare sys.getsizeof() of a list comprehension and a generator expression over
#      range(100_000). Print both with a label.
#
# Hints:
#   - For without_duplicates, keep a set of what you've already seen.
#   - For split_words: words = text.split(), then range(0, len(words), size).
#   - The leftover of a batch comes after the for loop.

raw_lines = [
    "  Employees get 24 days of paid leave per year.  ",
    "",
    "Use the VPN when working remotely from any public network.",
    "employees get 24 days of paid leave per year.",
    "   ",
    "The notice period is 60 days for all employees after probation.",
]

# Write your code below

