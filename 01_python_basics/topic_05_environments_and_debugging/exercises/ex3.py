# Topic 5 - Exercise 3: Reading tracebacks
#
# Each of the four functions below crashes with its test call.
#
# For each one:
#   1. Run ONLY its call and read the traceback from the bottom to the top.
#   2. Write a comment with three lines:
#         error:  the type and the message
#         place:  the line in YOUR code where it happens
#         cause:  why it happens, in one sentence
#   3. Repair the CAUSE. Don't just put try/except around it.
#
# One of the four is special: the line that crashes isn't the line that contains the mistake.
# Write down which one it is and how you noticed.

def total_tokens(calls):
    total = 0
    for call in calls:
        total += call["tokens"]
    return total


def best_chunk(chunks):
    ranked = sorted(chunks, key=lambda c: c["score"], reverse=True)
    return ranked[0]["text"]


def load_history(messages=None):
    messages = messages.append({"role": "system", "content": "Be brief."})
    return messages


def count_messages(messages):
    history = load_history(messages)
    return len(history)


def average_score(replies):
    scores = [reply.strip() for reply in replies]
    return sum(scores) / len(scores)


# Remove the # from ONE call at a time.
# total_tokens([{"tokens": 120}, {"token": 80}])
# best_chunk([])
# count_messages([{"role": "user", "content": "Hi"}])
# average_score(["4", "5", "3"])

# Write your code below
