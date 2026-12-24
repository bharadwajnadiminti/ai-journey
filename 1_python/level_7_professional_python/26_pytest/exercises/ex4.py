# Topic 26 - Exercise 4: Tests with files
#
# What to do:
#   1. Write tests for the two functions with tmp_path, so that nothing is written to your own folder.
#   2. Cases: write and read again, an empty list, a broken line in the middle, a missing file, Hindi characters.
#   3. Write a fixture results_file that already contains two results.
#   4. One of your tests should fail because of a real weakness in the code. Repair it.
#
# Hints:
#   - The files are opened without encoding. When does this cause trouble?
#   - What should happen with a broken line? Decide, and write it into the docstring.
#
# You're done when:
#   - All the tests pass, and git status shows no new files except for your code.

import json


def save_results(path, results):
    with open(path, "w") as file:
        for result in results:
            file.write(json.dumps(result, ensure_ascii=False) + "\n")


def load_results(path):
    with open(path) as file:
        return [json.loads(line) for line in file]

# Write your code below
