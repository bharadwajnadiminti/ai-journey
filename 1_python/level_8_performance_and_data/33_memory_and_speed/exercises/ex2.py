# Topic 33 - Exercise 2: Find the slow part
#
# What to do:
#   1. Write down your guess first: which function takes the most time?
#   2. Measure with cProfile, and copy the three most important lines of the report into a comment.
#   3. Repair the slowest function. The result must stay the same.
#   4. Write down both times and the factor.
#
# Hints:
#   - python -m cProfile -s tottime ex2.py
#   - What does "in" do with a list?
#
# You're done when:
#   - The program is at least 10 times faster.

import re


def load():
    return [f"  Document {n % 4000}: text number {n % 4000} " for n in range(12_000)]


def clean(texts):
    return [re.sub(r"\s+", " ", text).strip().lower() for text in texts]


def unique(texts):
    seen = []
    for text in texts:
        if text not in seen:
            seen.append(text)
    return seen


def main():
    print(len(unique(clean(load()))))


main()

# Write your code below
