# Ex 1: Model config card. Create variables for a model name, max tokens, temperature and a streaming flag. 
# Print each with its type(), then print a one-line summary with 
# an f-string, like Model gpt-4o-mini | 500 tokens | temp 0.70 | streaming: True (temperature always 2 decimals).

model_name = "gpt-4o-mini"
max_tokens = 500
temperature = 0.70
streaming_flag = True

print(model_name, type(model_name))
print(max_tokens, type(max_tokens))
print(f"{temperature:.2f}", type(temperature))
print(streaming_flag, type(streaming_flag))

print(f"Model {model_name} | {max_tokens} tokens | temp {temperature:.2f} | streaming: {streaming_flag} ")
