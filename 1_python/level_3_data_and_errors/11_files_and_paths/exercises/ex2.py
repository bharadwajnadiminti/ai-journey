# Topic 11 - Exercise 2: A log that grows
#
# What to do:
#   1. Write log(message). It adds one line to app.log next to the script, with the time in front.
#   2. Write last_lines(n), which returns the last n lines as a list.
#   3. Write count_level(level), which counts the lines that contain a level, such as "ERROR".
#   4. If the file doesn't exist yet, last_lines and count_level return [] and 0.
#   5. Run the script twice and show that the first lines are still there.
#
# Hints:
#   - Mode "a" adds at the end.
#   - datetime.now().strftime("%H:%M:%S") gives the time as text.
#
# You're done when:
#   - After the second run, the file has twice as many lines.

from datetime import datetime
from pathlib import Path

LOG_FILE = Path(__file__).parent / "app.log"
messages = ["INFO started", "ERROR model timeout", "INFO retry worked"]

# Write your code below
