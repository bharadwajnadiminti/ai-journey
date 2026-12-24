# Topic 16 - Exercise 4: A pipeline with
#
# What to do:
#   1. Write a class Step(function) so that step(value) calls the function.
#   2. step_a | step_b gives a new Step that first runs a and then b.
#   3. Build clean | shorten | number_of_words from the functions below and call the pipeline with one text.
#   4. Also allow a normal function on the right side: step | len
#   5. __repr__ shows the names of all the steps: clean | shorten | number_of_words
#
# Hints:
#   - | calls __or__, brackets call __call__.
#   - If the right side isn't a Step but callable, wrap it first.
#
# You're done when:
#   - The pipeline returns 5 for "  RAG adds documents to the prompt before the call  ".

def clean(text):
    return " ".join(text.split())


def shorten(text):
    return text[:25]


def number_of_words(text):
    return len(text.split())

# Write your code below
