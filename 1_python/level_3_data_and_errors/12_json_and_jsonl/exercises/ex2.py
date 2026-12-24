# Topic 12 - Exercise 2: There and back
#
# What to do:
#   1. Save the experiment below as experiment.json, with an indent of 2.
#   2. It contains a date and a set, which JSON can't store. Convert them with a function for default=.
#   3. Load the file again and turn both values back into a date and a set.
#   4. Show with == that the result is the same as the original.
#
# Hints:
#   - date.isoformat() and date.fromisoformat(text) belong together.
#   - The converter raises a TypeError for everything it doesn't know.
#
# You're done when:
#   - The comparison prints True.

from datetime import date
from pathlib import Path

FILE = Path(__file__).parent / "experiment.json"
experiment = {
    "name": "prompt_v3",
    "day": date(2026, 3, 1),
    "topics": {"leave", "vpn"},
    "accuracy": 0.91,
}

# Write your code below
