# Topic 3 - Exercise 4: Clean up a grown function
#
# handle_ticket below works, but it checks the input, chooses a model, builds the prompt,
# calls the model, counts the cost and prints, all in one place.
#
# 1. BEFORE you change anything, write three tests in test_ex4.py that record what it does today:
#    a short ticket, a long ticket, and an empty ticket.
# 2. Split it into functions that each do ONE thing:
#      check_ticket(text) -> str
#      choose_model(text) -> str
#      build_prompt(text) -> str
#      calculate_cost(model, tokens) -> float
# 3. Replace the if/elif chain for the prices with a dict.
# 4. Pass the model client in as an argument, so that the tests can use a fake one.
# 5. Printing happens only in main(), never inside the other functions.
# 6. Run your tests after EVERY single step, not only at the end.
#
# Then write in a comment: which of your new functions would you also use in another project?

def call_model(model, prompt):
    """Plays the model. Returns a text and the number of tokens."""
    return f"[{model}] We are looking into it.", len(prompt.split()) * 2


def handle_ticket(t):
    if t is None or t.strip() == "":
        print("empty ticket")
        return None
    t = t.strip()
    if len(t.split()) > 50:
        m = "large"
    else:
        m = "small"
    p = "You are a support assistant. Answer politely.\n\nTicket: " + t
    r, n = call_model(m, p)
    if m == "small":
        c = n / 1000000 * 0.5
    elif m == "large":
        c = n / 1000000 * 5
    else:
        c = 0
    print("model:", m, "tokens:", n, "cost:", round(c, 8))
    print(r)
    return {"model": m, "answer": r, "cost": c}


handle_ticket("My invoice is wrong.")

# Write your code below
