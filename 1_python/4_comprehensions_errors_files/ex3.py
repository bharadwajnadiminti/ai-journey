# Lesson 4 - Ex 3: Prompt library on disk (file I/O)
#
#   1. Write the 4 prompts below to a file called "prompts.txt", one per line.
#      Use  with open(..., "w", encoding="utf-8").
#   2. Append one more prompt, "What is an AI agent?", using mode "a".
#   3. Read the file back into a list, stripping each line and skipping blank lines.
#      Print how many prompts there are and each one with its number.
#   4. Print the longest prompt and its word count.
#   5. Write  load_prompts(path)  that returns the list of prompts, or [] and a
#      friendly message if the file doesn't exist. Test it with "missing.txt".
#
# Bonus points: use pathlib.Path for the file paths, and build the path next to
# this script with Path(__file__).parent so it works from any folder.
#
# Hints:
#   - write() doesn't add "\n" for you.
#   - max(prompts, key=len) returns the longest string.
#   - FileNotFoundError is the exception for a missing file.

prompts = [
    "What is RAG?",
    "",
    "Explain embeddings to a data analyst",
    "Why do we chunk documents before embedding them?",
]

# Write your code below

