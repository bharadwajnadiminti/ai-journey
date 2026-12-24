# Topic 22 - Exercise 2: A plan for experiments
#
# What to do:
#   1. Create all the combinations of the models, temperatures and prompts with product.
#   2. Turn each one into a dict with the keys model, temperature and prompt.
#   3. Split them into batches of 5 and print the number and the size of each batch.
#   4. Skip combinations with "large" and temperature 1.0, because they're too expensive.
#   5. Before you do anything, print how many calls this makes with 200 questions.
#
# Hints:
#   - itertools.batched exists since Python 3.12.
#   - enumerate(..., start=1) numbers the batches.
#
# You're done when:
#   - 10 combinations are left, in 2 batches, which makes 2000 calls.

models = ["small", "large"]
temperatures = [0.0, 0.5, 1.0]
prompts = ["short", "detailed"]
questions = 200

# Write your code below
