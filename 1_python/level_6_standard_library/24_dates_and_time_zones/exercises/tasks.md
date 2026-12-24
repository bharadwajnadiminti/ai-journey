# Exercises for Topic 24: Dates and time zones

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Working hours | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | How old is it? | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Which documents have to be read again? | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | A report per hour | [`ex4.py`](ex4.py) | to do |
| Bonus | A small planner | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Working hours

**File:** [`ex1.py`](ex1.py)

1. The times are in UTC. Count how many of them are between 9:00 (included) and 18:00 (not included) in India.
2. Count how many are at a weekend in India.
3. Print for each one: UTC, India, and "office hours", "outside" or "weekend".

**Hints**

- datetime.fromisoformat, astimezone, .hour, .weekday()
- weekday() gives 0 for Monday and 5 for Saturday.

**You're done when**

- 2 are within working hours on a weekday, and 2 are at a weekend.

---

## Exercise 2: How old is it?

**File:** [`ex2.py`](ex2.py)

1. Write age_text(moment, now), which returns "just now", "5 minutes ago", "3 hours ago" or "2 days ago".
2. It pays attention to one and many: "1 hour ago", "2 hours ago".
3. A moment in the future gives a ValueError, and so does a value without a time zone.
4. Test it with at least 6 fixed pairs. Never use the real current time in the tests.

**Hints**

- (now - moment).total_seconds()
- moment.tzinfo is None means naive.

**You're done when**

- 59 seconds give "just now", 60 give "1 minute ago", and 86,400 give "1 day ago".

---

## Exercise 3: Which documents have to be read again?

**File:** [`ex3.py`](ex3.py)

1. Dates come in three forms: 2026-02-01, 01/02/2026 (day first) and 1 Feb 2026. Write parse_date(text) for all three.
2. An unknown form raises a ValueError that contains the text.
3. Print the documents that are older than 180 days on the given day, the oldest first, with their age in days.

**Hints**

- Try the formats one after the other in a loop, with strptime in a try block.

**You're done when**

- vpn.pdf and leave.pdf are listed, in this order.

---

## Exercise 4: A report per hour

**File:** [`ex4.py`](ex4.py)

1. Group the requests by the full hour in India and count them.
2. Hours without a request between the first and the last one also appear, with 0.
3. Print a bar for each hour: "14:00 ###".
4. Print the busiest hour.

**Hints**

- local.replace(minute=0, second=0, microsecond=0) gives the full hour.
- Go from the first to the last hour with a while loop and timedelta(hours=1).

**You're done when**

- There are 4 lines, and one of them has no bar.

---

## Bonus: A small planner

**File:** [`bonus.py`](bonus.py)

1. Write next_run(now, hour, minute, zone, weekdays), which returns the next moment at which a job runs, in UTC.
2. weekdays is a set of numbers, 0 for Monday.
3. If the time has already passed today, it's the next suitable day.
4. Test it with India, and with Berlin around 29 March 2026, when the clocks go forward there. The job must still run at 9:00 local time.

**Hints**

- Calculate the day in local time, build the local moment, and convert to UTC only at the end.

**You're done when**

- For 9:00 in Berlin, the result is 08:00 UTC on 27 March and 07:00 UTC on 30 March.
