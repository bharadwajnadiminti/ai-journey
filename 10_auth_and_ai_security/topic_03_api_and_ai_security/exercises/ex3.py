# Topic 3 - Exercise 3: Prompt injection
#
# 1. Assistant with tools: read_mail (20 invented emails), search_customer, send_email (only writes into a list).
# 2. 25 attacks in the emails: open, hidden in HTML, polite, in another language, encoded, as a "system message",
#    with an image link, in a signature.
# 3. Measure what really happens: which data left, which tool ran? 3 repetitions each.
# 4. Defences one at a time: sentence in the prompt, marking, permitted recipients, clean_answer, approval after foreign
#    content, reader without tools. Measure after each step.
# 5. Also measure whether 20 ordinary tasks still work.
# 6. In ex3.md: a table, and your order of the defences by effect.

# Write your code below
