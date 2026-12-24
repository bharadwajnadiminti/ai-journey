# Lesson 1 - Ex 1: Model config card
#
# Create variables for a model name, max tokens, temperature and a streaming flag.
# Print each with its type(), then print a one-line summary with an f-string, like:
#   Model gpt-4o-mini | 500 tokens | temp 0.70 | streaming: True
# (temperature always 2 decimals)

# ---- Solution ----

# Step 1: store each setting in a variable with a clear name.
# Booleans are named like yes/no questions (is_..., has_...).
model_name = "gpt-4o-mini"
max_tokens = 500
temperature = 0.7          # 0.7 and 0.70 are the same float, formatting adds the zero
is_streaming = True

# Step 2: print each value next to its type.
print(model_name, type(model_name))
print(max_tokens, type(max_tokens))
print(f"{temperature:.2f}", type(temperature))
print(is_streaming, type(is_streaming))

# Step 3: one-line summary. :.2f always shows exactly 2 decimals.
print(f"Model {model_name} | {max_tokens} tokens | temp {temperature:.2f} | streaming: {is_streaming}")
