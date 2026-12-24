# Topic 30 - Exercise 2: Read three tracebacks
#
# What to do:
#   1. For each traceback: what happened, in which line of your own code, and what's the most likely cause?
#   2. What would you look at first in order to check your guess?
#   3. Which one can't be repaired by changing the line that's named?
#
# Hints:
#   - site-packages means that it's a library.
#
# You're done when:
#   - You have three answers with two or three sentences each.

traceback_1 = '''
  File "app/service.py", line 22, in answer
    return reply["choices"][0]["text"]
KeyError: 'choices'
'''
traceback_2 = '''
  File "app/report.py", line 9, in average
    return sum(scores) / len(scores)
ZeroDivisionError: division by zero
'''
traceback_3 = '''
  File "app/index.py", line 41, in load
    data = json.loads(path.read_text())
  File "C:/Python313/Lib/encodings/cp1252.py", line 23, in decode
UnicodeDecodeError: 'charmap' codec can't decode byte 0x81 in position 210
'''

# Write your code below
