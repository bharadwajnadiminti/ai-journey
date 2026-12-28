# Topic 3 - Exercise 4: A cache that doesn't leak
#
# 1. A function cached_answer(question, user, llm) with a sensible key.
# 2. Tests, each with a counter for the calls to the model:
#      - the same question twice: 1 call
#      - different upper and lower case, spaces and question mark: 1 call
#      - another department: 2 calls, and Ben never sees Asha's answer
#      - new version of the prompt: 2 calls
#      - the model fails: the error isn't cached
#      - 20 requests at the same time for the same new question: 1 call
#      - Redis is gone: the answer arrives anyway
# 3. A limit per user: 10 requests AND 20,000 tokens per minute.
# 4. Print the share of hits for a list of 200 questions in which some appear often.

# Write your code below
