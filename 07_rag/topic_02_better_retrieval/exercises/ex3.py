# Topic 2 - Exercise 3: Understanding follow-up questions
#
# 1. Write 15 conversations with 3 to 5 messages. The last question is only understandable with the
#    history. In 4 of them, it begins a completely new topic.
# 2. understand(history, question) -> one call with a schema: standalone question, partial questions
#    (1 to 3), filters (year, department; null if not named), target (documents, database, small talk).
# 3. Checks in the code: codes and numbers are kept, filters only from known values.
# 4. Recall@5 for the last question: unchanged, with the whole history in one string, rewritten.
# 5. If the call fails or takes longer than 2 seconds, search with the original question.

# Write your code below
