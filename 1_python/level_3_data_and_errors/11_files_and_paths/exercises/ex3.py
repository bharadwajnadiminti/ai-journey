# Topic 11 - Exercise 3: An overview of a folder
#
# What to do:
#   1. The code below creates a small folder with documents.
#   2. Print for each .md file: the path from the start folder, the number of words, and "EMPTY" if there's no text in it.
#   3. Print the number of files per ending, for example {".md": 3, ".txt": 1}.
#   4. Print the file with the most words.
#
# Hints:
#   - sorted(folder.rglob("*.md")) finds them in a fixed order.
#   - path.suffix is the ending. path.is_file() skips folders.
#
# You're done when:
#   - Three .md files are listed, and one of them is marked as EMPTY.

from pathlib import Path

folder = Path(__file__).parent / "sample_docs"
files = {
    "hr/leave.md": "Employees get 24 days of paid leave per year.",
    "hr/notice.md": "",
    "it/vpn.md": "Use the VPN when working remotely.",
    "it/old.txt": "Not used any more.",
}
for name, text in files.items():
    path = folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

# Write your code below
