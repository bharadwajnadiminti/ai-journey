# Topic 35 - Exercise 2: Clean without cheating
#
# What to do:
#   1. Count the missing values per column, and look at the rows. Why are they missing?
#   2. Clean up model and topic (upper and lower case, spaces), and remove duplicate ids.
#   3. Calculate the accuracy per model twice: once without the rows in which seconds is missing, and once with them, counted as wrong.
#   4. Write in a comment which number is the honest one, and why.
#
# Hints:
#   - .str.strip().str.lower()
#   - correct can be empty as well. fillna(False), but only if you can give a reason.
#
# You're done when:
#   - For small, the two numbers are 1.0 and 0.5.

import io

import pandas as pd

csv = io.StringIO("""id,model,topic,seconds,correct
1,small,leave,1.1,True
2,Small,leave ,0.9,True
3,small,vpn,,
4,small,vpn,,
5,large,leave,3.0,True
5,large,leave,3.0,True
6,large,VPN,3.4,False
""")
df = pd.read_csv(csv)

# Write your code below
