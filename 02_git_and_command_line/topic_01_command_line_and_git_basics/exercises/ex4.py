# Topic 1 - Exercise 4: A key in the history
#
# 1. find_secrets(text) -> list[tuple[int, str]]
#      Returns the line number and the name of the rule for each line that looks like a secret.
#      Rules:
#        - "aws key"      AKIA followed by 16 capital letters or digits
#        - "llm key"      sk- followed by at least 20 letters, digits, _ or -
#        - "password"     password = "..." or api_key = "..." with at least 8 characters
# 2. Ignore lines that contain "# allow-secret".
# 3. scan(folder) -> int
#      Goes through all .py, .md, .env, .toml and .json files, prints
#         settings.py:12  llm key
#      and returns the number of places. NEVER print the secret itself.
# 4. The program ends with exit code 1 if it found something, and otherwise with 0.
# 5. Try it on the prompt-lab folder, with a made-up key.
#
# Then answer in a comment: why isn't it enough to delete the key in a new commit?
# And what are the first two things you do when a real key has been pushed?

# Write your code below
