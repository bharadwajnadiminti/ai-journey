# Topic 3 - Exercise 2: Save money without losing quality
#
# Starting point: a function that answers questions about a handbook of 6,000 tokens. The date is at the
# top of the prompt, the whole handbook is always sent, and a large model answers everything.
#
# 1. 30 questions with key facts that must be in the answer. Measure quality, tokens, costs.
# 2. Rearrange the prompt for caching. Show with the usage numbers (or with a function that compares the
#    common beginning of two prompts) how much can be reused.
# 3. A small model for easy questions, with rules for routing.
# 4. An answer cache for exactly the same questions. The key contains everything that's needed.
# 5. After each step, a row in ex2.md: measure, quality, costs per 1,000 questions, p95.
# 6. Which step would you leave out, and why?

# Write your code below
