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

# ---- Solution ----

# Step 1: keep asking until the user types exit.
while True:
    # Clean the input once, then use the clean value everywhere.
    user_message = input("You (type 'exit' to quit): ").strip()

    # Step 2: stop on "exit" in any case, e.g. "EXIT" or "  Exit ".
    if user_message.lower() == "exit":
        break

    # Step 3: empty or spaces-only input: warn and ask again without saving.
    if user_message == "":
        print("Warning: please enter a message.")
        continue

    # Step 4: save it in the same shape chat APIs expect.
    messages.append({"role": "user", "content": user_message})

# Step 5: show the history and the total character count.
total_chars = 0
for number, message in enumerate(messages, start=1):
    print(f"Message #{number}: {message['content']}")
    total_chars += len(message["content"])

print(f"Total characters: {total_chars}")
