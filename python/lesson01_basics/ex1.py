# Lesson 1 - Ex 1: Model config card
#
# Create variables for a model name, max tokens, temperature and a streaming flag.
# Print each with its type(), then print a one-line summary with an f-string, like:
#   Model gpt-4o-mini | 500 tokens | temp 0.70 | streaming: True
# (temperature always 2 decimals)

model_name = "gpt-4o-mini"
max_tokens = 500
temperature = 0.7
is_streaming = True  # FIX: booleans read best as yes/no questions (was streaming_flag)

print(model_name, type(model_name))
print(max_tokens, type(max_tokens))
print(f"{temperature:.2f}", type(temperature))
print(is_streaming, type(is_streaming))

# FIX: removed the trailing space before the closing quote
print(f"Model {model_name} | {max_tokens} tokens | temp {temperature:.2f} | streaming: {is_streaming}")
