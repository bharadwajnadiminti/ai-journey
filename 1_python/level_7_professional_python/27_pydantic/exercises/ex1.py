# Topic 27 - Exercise 1: Checking model answers with Pydantic (BaseModel, Field, validators)
#
# A model extracts data from invoices and answers with JSON. You check the answers.
#
# 1. class LineItem(BaseModel)
#      description   text, at least 1 character
#      quantity      int, at least 1
#      unit_price    float, not negative
#      total         a @property: quantity * unit_price
#
# 2. class Invoice(BaseModel)
#      number        text. A validator removes spaces at the ends and turns it into upper case.
#                    It must begin with "INV-", otherwise ValueError.
#      currency      only "INR", "USD" or "EUR"
#      items         list of LineItem, at least one
#      stated_total  float
#      totals_match()   True if the sum of the items equals stated_total (tolerance 0.01)
#
# 3. check_replies(replies) -> tuple[list[Invoice], list[str]]
#      Returns the valid invoices and, for the others, one readable line each, such as
#         "reply 3: currency: Input should be 'INR', 'USD' or 'EUR'"
#
# 4. extract(text, model, attempts=3) -> Invoice
#      Asks the model, checks the answer, and if there's an error, sends it back with the
#      error message (see "Structured output from a model" in the notes). Raises ValueError after the last attempt.
#
# Then:
#   1. Run check_replies on the replies below. Print the valid ones and the problems.
#   2. For each valid invoice, print whether the totals match. One of them doesn't. That's
#      something Pydantic's type check can't see, so why is it worth checking? (comment)
#   3. Test extract with a fake model that answers wrongly first and then correctly.
#      Print how many attempts were needed.
#   4. Print Invoice.model_json_schema() with json.dumps(..., indent=2).
#
# Hints:
#   - Field(min_length=1) works for lists too.
#   - error.errors() gives a list of dicts with "loc" and "msg". Join loc with dots:
#     ".".join(str(part) for part in problem["loc"])
#   - One reply isn't even JSON. model_validate_json raises a ValidationError there as well.

replies = [
    '{"number": " inv-101 ", "currency": "INR", "stated_total": 2500.0, "items": '
    '[{"description": "GPU hours", "quantity": 10, "unit_price": 250}]}',
    '{"number": "INV-102", "currency": "USD", "stated_total": 90.0, "items": '
    '[{"description": "API calls", "quantity": "3", "unit_price": 20.0}]}',
    '{"number": "INV-103", "currency": "Rupees", "stated_total": 10, "items": '
    '[{"description": "Storage", "quantity": 1, "unit_price": 10}]}',
    '{"number": "104", "currency": "EUR", "stated_total": 5, "items": []}',
    "Sure! Here is the invoice you asked for.",
]

# Write your code below

