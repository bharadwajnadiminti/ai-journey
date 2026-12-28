# Topic 2 - Bonus: Find the cause automatically
#
# 1. For each question, you know the right sentence in the document.
# 2. Check in this order: is the sentence in the text extracted? In exactly one chunk, or cut? In the 50
#    candidates? In the 5 passages in the prompt? Is the fact in the answer? Did a check reject it?
# 3. Output per question: the first step that failed, with evidence (place, neighbouring chunks).
# 4. A summary: number per cause, and a suggestion of what to work on first.
# 5. Run it before and after an improvement, and show which causes have become fewer.

# Write your code below
