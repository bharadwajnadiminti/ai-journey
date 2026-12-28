# Topic 2 - Exercise 3: Invoices with a check and a person
#
# 1. Create 100 invoices as PDF or text with a program: 10 suppliers, different layouts, 15 with planted problems (wrong sum, duplicate, new IBAN, not an invoice).
# 2. Pipeline with states in a database. Each step can be repeated, and the original is never changed.
# 3. Extraction with structured output, amounts as Decimal.
# 4. rules.py: sums, date, supplier, duplicate, bank details. One retry with the error message to the model.
# 5. A score from at least 3 signals. Curve: share automatic against share wrong. Choose the threshold by costs.
# 6. review.py: a list of the unsure cases, with only the unsure fields. Corrections go into the eval dataset.

# Write your code below
