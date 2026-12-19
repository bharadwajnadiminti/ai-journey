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
while True: 
    input_str = input()

    if input_str.lower() == 'exit':
        break

    elif input_str.strip() == '':
        print("Warning : Please enter a valid message.")
        continue

    else:
        messages.append({"role": "user", "content": input_str})

len_char = 0 
for counter, message in enumerate(messages, start=1):
    print(f"Message_id #{counter} : {message['content']}")
    len_char += len(message['content'])

print(f"Total number of characters : {len_char}")