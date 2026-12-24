# Topic 24 - Bonus: A small planner
#
# What to do:
#   1. Write next_run(now, hour, minute, zone, weekdays), which returns the next moment at which a job runs, in UTC.
#   2. weekdays is a set of numbers, 0 for Monday.
#   3. If the time has already passed today, it's the next suitable day.
#   4. Test it with India, and with Berlin around 29 March 2026, when the clocks go forward there. The job must still run at 9:00 local time.
#
# Hints:
#   - Calculate the day in local time, build the local moment, and convert to UTC only at the end.
#
# You're done when:
#   - For 9:00 in Berlin, the result is 08:00 UTC on 27 March and 07:00 UTC on 30 March.

# Write your code below
