# Topic 32 - Exercise 3: Choose the right tool
#
# What to do:
#   1. For each task, decide: async, threads, processes, or none of them. Give a reason in one sentence.
#   2. Try out two of them: write a small simulation (sleep for waiting, a loop for calculating), and measure whether you were right.
#
# Hints:
#   - Ask each time: does it wait or does it calculate, and what does the library support?
#
# You're done when:
#   - You have eight decisions with reasons, and two measurements.

tasks = [
    "send 2,000 questions to a model with an async client",
    "upload 300 files with boto3",
    "count words in 50 GB of text with pure Python",
    "multiply two large NumPy matrices",
    "answer 100 users at the same time in FastAPI",
    "resize 10,000 images with a library that's written in C and releases the GIL",
    "read one small settings file",
    "parse 5,000 PDF files with a library written in pure Python",
]

# Write your code below
