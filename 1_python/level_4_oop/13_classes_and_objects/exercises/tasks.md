# Exercises for Topic 13: Classes and objects

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | TokenBudget | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Conversation | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | A running average | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | From functions to a class | [`ex4.py`](ex4.py) | to do |
| Bonus | A session store | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: TokenBudget

**File:** [`ex1.py`](ex1.py)

Write a class that keeps track of how many tokens a user has used, and refuses to go over the limit.

**Hints**

- Check whether the new total would be too large before you add anything.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: Conversation

**File:** [`ex2.py`](ex2.py)

Write a class for a chat with its own list of messages, and show that two conversations don't influence each other.

**Hints**

- Create the list in __init__ and not directly below the class line.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 3: A running average

**File:** [`ex3.py`](ex3.py)

1. Write a class ScoreTracker with a method add(score).
2. It has the properties average, best and count.
3. add raises a ValueError for scores that aren't between 0 and 1.
4. average and best return None as long as there are no scores.
5. __repr__ returns something like ScoreTracker(count=3, average=0.80).
6. Try to set tracker.average = 5 and catch the error. Explain in a comment why that's good.

**Hints**

- A @property without a setter can't be set from outside.
- Which exception is it? Run it once without try and read the last line.

**You're done when**

- The scores 0.9, 0.7 and 0.8 give an average of 0.80 and a best value of 0.9.

---

## Exercise 4: From functions to a class

**File:** [`ex4.py`](ex4.py)

1. The code below passes the same dict to every function. Turn it into a class Cache.
2. It has the methods get(prompt), put(prompt, answer) and stats().
3. Upper and lower case and spaces at the ends make no difference to the key.
4. Two caches must be independent of each other. Show that.

**Hints**

- Put the cleaning of the key into its own method, _key(prompt).

**You're done when**

- "What is RAG?" and "  what is rag? " count as the same prompt.

---

## Bonus: A session store

**File:** [`bonus.py`](bonus.py)

1. Write a class SessionStore that manages one conversation per user ID. Use your Conversation from exercise 2.
2. get(user_id) returns the user's conversation and creates it the first time.
3. delete(user_id) removes it. Deleting an unknown user isn't an error.
4. There may be at most max_sessions conversations. If a new one is added, the one that hasn't been used for the longest time is removed.
5. Show that user A never sees messages of user B.

**Hints**

- A dict keeps the order in which keys were added. pop the key and add it again to move it to the end.
- next(iter(d)) is the oldest key.

**You're done when**

- With max_sessions=2 and the users a, b, a, c, the session of b is removed.
