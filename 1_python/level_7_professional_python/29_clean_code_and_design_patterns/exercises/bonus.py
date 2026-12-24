# Topic 29 - Bonus: Review a pull request
#
# What to do:
#   1. Read the code below as if a colleague had sent it to you. Write at least 8 comments: what's the problem, why does it matter, and what do you suggest?
#   2. Mark each one as "must" or "idea".
#   3. Then write your own version, with tests.
#
# Hints:
#   - Look for: secrets, SQL, errors that disappear, default values, names, dependencies, and what happens when nothing is found.
#
# You're done when:
#   - You've found the security problems, and your version can be tested without a database or a model.

review_this = '''
import db, llm
KEY = "sk-live-9f8e7d"

def do(q, u, hist=[]):
    try:
        r = db.run("select text from docs where text like '%" + q + "%'")
        hist.append(q)
        a = llm.call(KEY, "Answer: " + str(r) + q, 0.7)
        print("LOG", u, q, KEY)
        if a != None:
            return a
    except:
        return ""
'''

# Write your code below
