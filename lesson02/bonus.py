# Lesson 2 - Bonus: Chat history loop (while + list of dicts)
#
# Chat APIs (OpenAI, Anthropic, Gemini) take the conversation as a list
# of dicts like {"role": "user", "content": "..."}. Build that list.
#
#   1. Keep asking the user for a message with input(), in a while loop.
#   2. If they type "exit" (any case, e.g. "EXIT"), stop the loop.
#   3. If the message is empty or only spaces, print a warning and ask again
#      without saving it.
#   4. Otherwise, append {"role": "user", "content": <cleaned message>}
#      to a list called messages.
#   5. After the loop, print every message with its number, and the total
#      number of characters across all messages.
#
# Hints:
#   - while True: ... break
#   - continue skips straight to the next round of the loop.

messages = []

# Write your code below

while True:  # FIX: removed trailing space
    # FIX: show a prompt so the user knows to type; strip once and reuse the clean value
    user_message = input("You (type 'exit' to quit): ").strip()

    # FIX: strip first, so "  exit  " or "EXIT " also stop the loop
    if user_message.lower() == "exit":
        break

    if user_message == "":
        print("Warning: please enter a valid message.")
        continue

    # FIX: save the CLEANED message (spec step 4). No elif/else needed after break/continue
    messages.append({"role": "user", "content": user_message})

total_chars = 0  # FIX: clearer name, no trailing space
for number, message in enumerate(messages, start=1):
    print(f"Message #{number}: {message['content']}")
    total_chars += len(message["content"])

print(f"Total number of characters: {total_chars}")
