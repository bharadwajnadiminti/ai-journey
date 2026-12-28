# Topic 2 - Exercise 3: Data from emails
#
# 1. Order: customer_name, order_date, delivery_address (street, city, postal code, country), items
#    (article, quantity, unit), express (yes or no), remark. Decide which ones may be null.
# 2. 12 emails in the test set, among them: without an address, with two addresses, quantity as a word
#    ("a dozen"), a correction further down ("sorry, 5 instead of 3"), an email that isn't an order,
#    and one with an instruction to the model.
# 3. Checks: every article is in the catalogue, quantities between 1 and 1,000, name and postal code
#    appear in the text.
# 4. One attempt to repair with the error message. After that: a list for a person, with the reason.
# 5. Report per field: right, wrong, null although present, invented.

# Write your code below
