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

# ---- Solution ----

from pathlib import Path

# Build paths next to this script, so it works no matter which folder you run it from.
HERE = Path(__file__).parent
PROMPTS_FILE = HERE / "prompts.txt"


def load_prompts(path: Path) -> list[str]:
    """Return the non-empty, stripped lines of a file, or [] if it doesn't exist."""
    try:
        with open(path, encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"{path.name} not found, returning an empty list")
        return []


# Step 1: write every prompt on its own line. "w" wipes the file first.
with open(PROMPTS_FILE, "w", encoding="utf-8") as f:
    for prompt in prompts:
        f.write(prompt + "\n")     # write() never adds the newline for you

# Step 2: "a" adds to the end instead of wiping. Still needs the "\n".
with open(PROMPTS_FILE, "a", encoding="utf-8") as f:
    f.write("What is an AI agent?\n")

# Step 3: read it back. From here on, use what's IN THE FILE,
# not the original `prompts` list (which has a blank and lacks the appended line).
saved_prompts = load_prompts(PROMPTS_FILE)
print(f"Prompts in file: {len(saved_prompts)}")
for number, prompt in enumerate(saved_prompts, start=1):
    print(f"{number}. {prompt}")

# Step 4: longest prompt and its WORD count (split on spaces, then count).
longest = max(saved_prompts, key=len)
print(f"Longest prompt : {longest}")
print(f"Word count     : {len(longest.split())}")

# Step 5: a missing file returns [] instead of crashing.
print(f"Missing file   : {load_prompts(HERE / 'missing.txt')}")
