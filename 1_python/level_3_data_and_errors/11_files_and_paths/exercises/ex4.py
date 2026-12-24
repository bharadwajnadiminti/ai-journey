# Topic 11 - Exercise 4: Clean a file line by line
#
# What to do:
#   1. Read raw_log.txt line by line, and write the cleaned lines to clean_log.txt at the same time.
#   2. Remove spaces at both ends, skip empty lines, and skip a line that's the same as the one before.
#   3. Never have the whole file in memory: no read(), no readlines(), no list with all the lines.
#   4. Print how many lines were read, written and skipped.
#
# Hints:
#   - You can open two files in one with statement: with open(a) as source, open(b, "w") as target:
#   - Remember only the previous line in a variable.
#
# You're done when:
#   - 7 lines are read, 4 are written, and 3 are skipped.

from pathlib import Path

RAW = Path(__file__).parent / "raw_log.txt"
CLEAN = Path(__file__).parent / "clean_log.txt"
RAW.write_text("start\nstart\n\n  load model  \nask\nask\ndone\n", encoding="utf-8")

# Write your code below
