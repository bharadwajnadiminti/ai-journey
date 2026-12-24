# Topic 11 - Bonus: Prompts with versions
#
# What to do:
#   1. Write save_prompt(name, text). It saves name_v1.txt, and the next time name_v2.txt, and so on. An old version is never overwritten.
#   2. If the text is the same as in the newest version, nothing is saved.
#   3. Write load_prompt(name, version=None). Without a version, it returns the newest.
#   4. Unknown names give a FileNotFoundError that lists the available names.
#
# Hints:
#   - The number is behind the last "_v" in path.stem.
#   - Sort by number and not by text, otherwise v10 comes before v2.
#
# You're done when:
#   - After saving 11 different texts, load_prompt returns number 11 and not number 9.

from pathlib import Path

PROMPTS = Path(__file__).parent / "prompt_versions"

# Write your code below
