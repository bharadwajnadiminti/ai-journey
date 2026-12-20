# Lesson 4 - Ex 3: Prompt library on disk (file I/O)
#
#   1. Write the 4 prompts below to a file called "prompts.txt", one per line.
#      Use  with open(..., "w", encoding="utf-8").
#   2. Append one more prompt, "What is an AI agent?", using mode "a".
#   3. Read the file back into a list, stripping each line and skipping blank lines.
#      Print how many prompts there are and each one with its number.
#   4. Print the longest prompt and its word count.
#   5. Write  load_prompts(path)  that returns the list of prompts, or [] and a
#      friendly message if the file doesn't exist. Test it with "missing.txt".
#
# Bonus points: use pathlib.Path for the file paths, and build the path next to
# this script with Path(__file__).parent so it works from any folder.
#
# Hints:
#   - write() doesn't add "\n" for you.
#   - max(prompts, key=len) returns the longest string.
#   - FileNotFoundError is the exception for a missing file.

prompts = [
    "What is RAG?",
    "",
    "Explain embeddings to a data analyst",
    "Why do we chunk documents before embedding them?",
]

# Write your code below

with open('prompts.txt', 'w', encoding='utf-8') as f:
    for prompt in prompts:
        f.write(prompt + '\n')

with open('prompts.txt', 'a', encoding='utf-8') as f:
    f.write('What is an AI agent?')

cleaned_prompts = []
try:
    with open('prompts.txt', 'r', encoding='utf-8') as f:
        for line in f.readlines():
            line = line.strip()
            if line:
                cleaned_prompts.append(line)
except FileNotFoundError:
    print("File doesn't exists")

print(f"Total prompts : {len(cleaned_prompts)}")

for num, prompt in enumerate(prompts, start= 1):
    print(f"{num}. {prompt}")

longest_prompt = max(prompts, key=len)
print(longest_prompt)
print(len(longest_prompt))

def load_prompts(path):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.readlines()
        
    except FileNotFoundError as e:
        print(f"{path} file is not present")
        return []

print(load_prompts('prompts.txt'))
print(load_prompts('missing.txt'))