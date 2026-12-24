# Topic 17 - Exercise 1: Several constructors
#
# What to do:
#   1. Write a dataclass ModelConfig(model, temperature=0.2, max_tokens=500).
#   2. Add the class methods from_dict, from_json and from_env.
#   3. Unknown keys raise a ValueError that names them.
#   4. Create a subclass StrictConfig and show that StrictConfig.from_dict(...) returns a StrictConfig.
#
# Hints:
#   - The class methods can call each other: from_json reads the text and passes the dict to from_dict.
#   - set(data) - set(cls.__dataclass_fields__) gives you the unknown keys.
#
# You're done when:
#   - {"model": "small", "temprature": 0.5} gives an error that names "temprature".

# Write your code below
