# Topic 27 - Exercise 3: Dates and money
#
# What to do:
#   1. Write a model LeaveRequest with employee_id (such as E-1234), start, end and type ("paid", "unpaid" or "sick").
#   2. start and end are real dates. end must not be before start.
#   3. A property days gives the number of days, counting the first and the last one.
#   4. employee_id is checked with a pattern.
#   5. Turn an object into JSON and back, and compare the two.
#   6. Print the schema, and explain in a comment what a model could learn from it, and what it couldn't.
#
# Hints:
#   - Field(pattern=r"^E-\d{4}$")
#   - The rule about start and end needs a model_validator, because it looks at two fields.
#
# You're done when:
#   - 2026-03-02 to 2026-03-06 are 5 days, and the wrong order gives a clear message.

# Write your code below
