# 7: Dates and time zones

**[Topic 2: Standard library](../README.md#topic-2-standard-library)** · **Sub-topic 7 of 18** · [All topics](../README.md) · [Exercises for Topic 2](exercises/tasks.md) · [For later](../../START_HERE.md#the-core-notes)

**Previous:** [6: Regular expressions](06_regular_expressions.md) · **Next:** [8: Testing with pytest](../topic_03_testing_and_design/08_pytest.md)

---

## Overview

Dates look simple and cause some of the most annoying bugs. Most of them have the same reason: somebody forgot the time zone. This sub-topic shows how to calculate with dates and which rule protects you from almost all the problems.

**After this sub-topic you can**

- create dates, read them from text and write them as text
- calculate with periods of time
- convert between time zones
- measure how long something takes

**Why an AI Engineer needs it:** the logs of your application, the limits per day and user, the age of a document in the index: all of these are times. Servers in the cloud run on UTC, but your users live in India, which is five and a half hours ahead.

## 1. The basic types

```python
from datetime import date, datetime, timedelta

day = date(2026, 12, 22)
moment = datetime(2026, 12, 22, 21, 30)
print(day.isoformat(), moment.isoformat())     # 2026-12-22 2026-12-22T21:30:00
print(day.strftime("%d %B %Y"))                # 22 December 2026
print(day + timedelta(days=30))                # 2027-01-21
print((date(2027, 1, 1) - day).days)           # 10
```

- `date` is a day, `datetime` is a day with a time.
- `timedelta` is a length of time. You can add it and subtract it, and that way you never have to think about how many days a month has.

From text to date and back:

```python
print(datetime.strptime("22/12/2026 21:30", "%d/%m/%Y %H:%M"))   # 2026-12-22 21:30:00
print(datetime.fromisoformat("2026-12-22T21:30:00+05:30"))       # 2026-12-22 21:30:00+05:30
```

`strptime` (p for "parse") reads a text, `strftime` (f for "format") writes one. For exchanging data between programs, always use the ISO format `2026-12-22`. It's unambiguous, and it sorts correctly even as text. `03/04/2026` means April in India and March in the USA.

## 2. Time zones: the source of many bugs

What time is "21:30"? It depends on where you are. A `datetime` without a time zone is called **naive**, one with a time zone is called **aware**.

```python
from datetime import timezone
from zoneinfo import ZoneInfo

utc = datetime(2026, 12, 22, 16, 0, tzinfo=timezone.utc)
india = utc.astimezone(ZoneInfo("Asia/Kolkata"))
print(india)               # 2026-12-22 21:30:00+05:30
print(utc == india)        # True      the same moment, shown differently
```

You can't compare or subtract the two kinds:

```python
try:
    datetime(2026, 12, 22) < utc
except TypeError as error:
    print(error)           # can't compare offset-naive and offset-aware datetimes
```

On Windows, `zoneinfo` needs the time zone data as an extra package: `pip install tzdata`.

**The rule that all professional teams follow:**

```mermaid
flowchart LR
    I["Input<br/>local time"] -->|"convert to UTC<br/>immediately"| S["Store and calculate<br/>always in UTC"]
    S -->|"convert only<br/>for display"| O["Output<br/>in the user's time zone"]
```

**How to read this diagram**

There are only two moments at which you convert. Read from left to right.

1. **At the entrance:** a time comes in, for example 14:05 in India. You convert it to UTC **immediately**, so 08:35.
2. **In the middle:** you store it and calculate with it, always in UTC. All times in your database now mean the same thing, and you can compare and subtract them.
3. **At the exit:** only when you show it do you convert it to the time zone of the user. A colleague in New York sees the same moment in their own local time.

If you follow this, the middle of your program doesn't need to know anything about time zones. Most mistakes come from local times in the middle, where one part of the program means India and another means UTC, and nobody can tell which is which.

You get the current time with `datetime.now(timezone.utc)`. Don't use `datetime.utcnow()`. It returns a naive value, and Python has marked it as outdated.

**Real example:** a server in the cloud runs on UTC. A report "questions per day" groups by the date of the server. Everything that users in India ask between midnight and 5:30 in the morning ends up on the previous day. The numbers look almost right, and that's exactly why nobody notices.

**The same moment in UTC and in India. Between 18:30 and midnight UTC, it's already the next day in India:**

```text
UTC     00:00        06:00        12:00         18:30       24:00
          |            |            |             |           |
          +---------------------------------------------------+
UTC       |                     1 March                       |
          +---------------------------------------+-----------+
India     |                1 March                |  2 March  |
          +---------------------------------------+-----------+
          |            |            |             |           |
India   05:30        11:30        17:30         00:00       05:30
```

**How to read this diagram**

The same 24 hours are drawn twice, once with the clock in UTC and once with the clock in India. Compare what stands vertically below each other, because that's the same moment.

1. **In UTC,** the whole width is one single day, 1 March.
2. **In India,** it's 5 hours and 30 minutes later. When it's 00:00 in UTC, it's already 05:30 there.
3. **At 18:30 UTC, midnight comes in India.** From there, it's 2 March, while UTC still has 1 March for another five and a half hours.

This is why numbers in reports don't match. If one colleague counts the requests of 1 March in UTC, and another counts them in Indian time, they get different results. Both have calculated correctly. They were only counting different 24 hours.

## 3. The day belongs to a time zone

"How many questions were asked on 1 March?" has no answer until you say in which time zone. This function counts by the day of the user:

```python
from collections import Counter
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

stored = [                                   # in the database, always UTC
    "2026-03-01T17:00:00+00:00",
    "2026-03-01T19:30:00+00:00",
    "2026-03-01T23:10:00+00:00",
]

def per_day(times: list[str], zone: str) -> dict[str, int]:
    local = [datetime.fromisoformat(t).astimezone(ZoneInfo(zone)) for t in times]
    return dict(Counter(t.date().isoformat() for t in local))

print(per_day(stored, "UTC"))              # {'2026-03-01': 3}
print(per_day(stored, "Asia/Kolkata"))     # {'2026-03-01': 1, '2026-03-02': 2}
```

The same three questions, and two different reports. Both are right, but only the second one answers what the office in India wanted to know.

```text
one moment:     28 Feb, 20:00 UTC   =   1 March, 01:30 in India   =   28 Feb, 15:00 in New York

UTC             ......28 Feb.........X....|....1 March..........
India           ..28 Feb..|..........X.........1 March..........

The moment X is the same. The day it belongs to isn't.
```

**How to read this diagram**

The X marks one single moment, for example a request to your assistant. The upper line shows it with the clocks of three places.

1. **In UTC,** it's 28 February, 20:00. In the picture, the X stands to the left of the line, so still on 28 February.
2. **In India,** it's already 01:30 on 1 March. The X stands to the right of the line.
3. **In New York,** it's the afternoon of 28 February.

So does this request belong to February or to March? There's no answer to that, as long as nobody says in which time zone. For a monthly bill, this has to be decided and written down.

**Remember:** a moment is the same everywhere. A day or a month always needs a time zone.

## 4. Formats: reading and writing

| Code | Meaning | Example |
|---|---|---|
| `%Y-%m-%d` | Year, month, day | 2026-03-01 |
| `%d %b %Y` | With the short name of the month | 01 Mar 2026 |
| `%H:%M:%S` | Time with 24 hours | 14:05:09 |
| `%I:%M %p` | Time with 12 hours | 02:05 PM |
| `%A` | Day of the week | Sunday |

```python
moment = datetime(2026, 3, 1, 14, 5, tzinfo=ZoneInfo("Asia/Kolkata"))
print(moment.strftime("%d %b %Y, %I:%M %p"))                # 01 Mar 2026, 02:05 PM
print(datetime.strptime("01/03/2026", "%d/%m/%Y").date())   # 2026-03-01
print(moment.isoformat())                                   # 2026-03-01T14:05:00+05:30
```

`strftime` writes (the f stands for format), `strptime` reads (the p stands for parse). For storing and for APIs, take `isoformat()`. This form is an international standard, it contains the time zone, and it sorts correctly as text, as long as all the values are in the same time zone.

## 5. Measuring how long something takes

```python
import time

start = time.perf_counter()
sum(range(100_000))
print(time.perf_counter() - start < 1)     # True
```

Use `perf_counter` and not `time.time()` for this. The normal clock can be corrected by the system in the middle of a measurement.

## Worked example: what do the logs say?

A model service writes one line per request. You want to know which model is slow and how many errors there are per day in India:

```python
import re
from collections import Counter, defaultdict
from datetime import datetime
from statistics import median
from zoneinfo import ZoneInfo

LOGS = """
2026-12-21T17:10:00+00:00 INFO model=small ms=420 user=asha@example.com
2026-12-21T19:05:00+00:00 ERROR model=large ms=9000 user=ravi@example.com
2026-12-21T19:20:00+00:00 INFO model=large ms=2100 user=asha@example.com
broken line
2026-12-22T03:00:00+00:00 INFO model=small ms=380 user=ravi@example.com
"""

LINE = re.compile(r"(?P<time>\S+) (?P<level>INFO|ERROR) model=(?P<model>\w+) ms=(?P<ms>\d+)")
INDIA = ZoneInfo("Asia/Kolkata")

times = defaultdict(list)
errors_per_day = Counter()
skipped = 0

for line in LOGS.strip().splitlines():
    match = LINE.match(line)
    if not match:
        skipped += 1
        continue
    times[match["model"]].append(int(match["ms"]))
    if match["level"] == "ERROR":
        day = datetime.fromisoformat(match["time"]).astimezone(INDIA).date()
        errors_per_day[day.isoformat()] += 1

for model, values in sorted(times.items()):
    print(f"{model:<6} {len(values)} requests, median {median(values):.0f} ms")
print("errors:", dict(errors_per_day))
print("skipped lines:", skipped)
```
```text
large  2 requests, median 5550 ms
small  2 requests, median 400 ms
errors: {'2026-12-22': 1}
skipped lines: 1
```

What to take from it:

- The error happened on 21 December in UTC but on 22 December in India.
- Lines that don't match are **counted** and not simply ignored. If 40 percent were skipped tomorrow, you'd want to know.
- The e-mail address of the user isn't read out at all. What you don't collect can't leak.

## How an AI Engineer uses this

A limit per user and day has to start again at midnight, and at midnight **for the user**. This function calculates when that is:

```python
from datetime import timedelta

def seconds_until_reset(now_utc: datetime, zone: str) -> int:
    """Return the seconds until the next midnight in the user's time zone."""
    local = now_utc.astimezone(ZoneInfo(zone))
    midnight = datetime.combine(local.date() + timedelta(days=1), datetime.min.time(), ZoneInfo(zone))
    return int((midnight.astimezone(timezone.utc) - now_utc).total_seconds())

now = datetime(2026, 3, 1, 17, 30, tzinfo=timezone.utc)      # 23:00 in India
print(seconds_until_reset(now, "Asia/Kolkata"))              # 3600
print(seconds_until_reset(now, "UTC"))                       # 23400
```

`now_utc` is an argument and isn't fetched inside the function. That's why it can be tested with any time you like, without waiting until midnight.

## Common mistakes

- Working with `datetime.now()` without a time zone on a server.
- Storing dates as `22/12/2026`.
- Calculating with 24 hours when you mean "tomorrow at the same time". In countries with summer time, there are days with 23 and 25 hours.
- Using `time.time()` for measurements. Use `time.perf_counter()`.

## Interview questions with answers

**Question 1: How do you deal with time zones in an application?**

**Answer:** Store and calculate everything in UTC with aware `datetime` objects, and convert to the user's time zone only for display. For reports per day, I decide explicitly in which time zone the day begins.

**Follow-up:** Why store the name of the zone and not only `+05:30`?

**Answer:** Many countries change their clocks in summer. The name `Europe/Berlin` contains these rules, a fixed offset doesn't. That's important for appointments in the future.

---

**Question 2: What's the difference between a naive and an aware datetime?**

**Answer:** A naive one has no time zone, so it isn't clear which moment is meant. An aware one has a time zone and stands for exactly one moment.

**Why it matters:** Python refuses to compare the two. But within a program that only uses naive values, nobody notices that the values come from different time zones.

**Real example:** The web server stores `datetime.now()` on a server in UTC, and a script on a laptop in India writes into the same table. The times differ by 5.5 hours, and the order of the events is wrong.

**Follow-up:** How do you get the current time correctly? **Answer:** `datetime.now(timezone.utc)`

---

**Question 3: Why do you store times in UTC?**

**Answer:** UTC has no summer time and is the same everywhere. So the order is always right, and every place can convert it for its own display.

**Why it matters:** Local times can occur twice. When the clocks go back in Europe, there are two moments that are both called 02:30.

**Real example:** An appointment in the future is the exception. If a meeting is at 10:00 in Berlin, you store the local time and the name of the zone, because the rules for summer time could change until then.

**Follow-up:** Why `Asia/Kolkata` and not `+05:30`? **Answer:** The name knows the rules of the zone, including summer time. The number is only right for one moment. For India it makes no difference, for Berlin or New York it does.

## Quick revision

| Task | Code |
|---|---|
| Now | `datetime.now(timezone.utc)` |
| Convert | `moment.astimezone(ZoneInfo("Asia/Kolkata"))` |
| Read ISO | `datetime.fromisoformat(text)` |
| Write ISO | `moment.isoformat()` |
| Three days earlier | `moment - timedelta(days=3)` |
| Measure | `time.perf_counter()` |

The rule: convert to UTC at the entrance, calculate in UTC, and convert to local time only for display.

```mermaid
flowchart LR
    A["time from outside"] --> B["give it its time zone"] --> C["convert to UTC"] --> D["store and calculate<br/>in UTC"] --> E["convert to the user's zone<br/>only for showing"]
```

**How to read this diagram**

This is the whole sub-topic as a recipe. Go through it from left to right with an example, "14:05" from a log file in India.

1. **Time from outside:** `14:05`. You don't know yet which time zone is meant. Python calls this a naive time.
2. **Give it its time zone:** you tell Python that it means `Asia/Kolkata`. This doesn't change the clock time. It only adds the missing information.
3. **Convert to UTC:** now it changes, to 08:35.
4. **Store and calculate:** always with this value.
5. **Show:** convert it to the zone of the person who's looking at it.

Steps 2 and 3 are often mixed up. Step 2 is `replace(tzinfo=...)`, and step 3 is `astimezone(...)`. If you leave out step 2, Python takes the time zone of the computer, and on a server that's usually a different one from your laptop.

## Quick self-check

1. In which time zone do you store times?
2. It's 20:00 UTC on 1 March. What's the date in India?
3. What does Python do if you compare a naive and an aware datetime with `<`?

<details>
<summary>Answers</summary>

1. UTC, as an aware `datetime`.
2. 2 March, 01:30.
3. It raises a `TypeError`.

</details>

## Resources

- [datetime](https://docs.python.org/3/library/datetime.html): all the types, and the table of format codes at the end
- [zoneinfo](https://docs.python.org/3/library/zoneinfo.html): time zones by name
- [time.perf_counter](https://docs.python.org/3/library/time.html#time.perf_counter): the right clock for measuring

---

**Practise:** [the exercises for Topic 2](exercises/tasks.md) cover all the sub-topics of Standard library.

**Previous:** [6: Regular expressions](06_regular_expressions.md) · **Next:** [8: Testing with pytest](../topic_03_testing_and_design/08_pytest.md)

*Last checked: December 2026 · [What was tested](../../START_HERE.md#what-was-tested-and-what-wasnt) · [Report a mistake](https://github.com/bharadwajnadiminti/ai-journey/issues/new?title=Mistake%20in%2003_professional_python/topic_02_standard_library/07_dates_and_time_zones.md)*
