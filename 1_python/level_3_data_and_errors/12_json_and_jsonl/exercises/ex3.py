# Topic 12 - Exercise 3: A dataset for fine-tuning
#
# What to do:
#   1. Turn each pair into the form {"messages": [{"role": "user", ...}, {"role": "assistant", ...}]}.
#   2. Write them to train.jsonl, one object per line. Hindi characters must be readable in the file.
#   3. Skip pairs with an empty question or answer, and count them.
#   4. Read the file again, check that every line has exactly two messages, and print the number of lines.
#
# Hints:
#   - json.dumps(row, ensure_ascii=False) + "\n"
#   - Open the file with encoding="utf-8" both times.
#
# You're done when:
#   - The file has 3 lines, and 1 pair was skipped.

from pathlib import Path

FILE = Path(__file__).parent / "train.jsonl"
pairs = [
    ("What is RAG?", "It adds documents to the prompt."),
    ("RAG क्या है?", "यह प्रॉम्प्ट में दस्तावेज़ जोड़ता है।"),
    ("What is LoRA?", ""),
    ('What does "token" mean?', "A small piece of text."),
]

# Write your code below
