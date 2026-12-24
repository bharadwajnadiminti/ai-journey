# Topic 29 - Exercise 3: Two providers, one interface
#
# What to do:
#   1. The two classes below come from two invented providers and can't be changed. Write an adapter for each, with generate(prompt) -> str.
#   2. Write a factory create_model(name), which knows both names and gives a helpful error for unknown ones.
#   3. Write FallbackLLM(first, second), which tries the second one if the first one fails. It also has generate.
#   4. Write a function answer(question, model) that doesn't notice any difference.
#
# Hints:
#   - The adapter keeps the foreign object inside and translates the call and the answer.
#
# You're done when:
#   - answer works with both adapters and with FallbackLLM, and no "if provider ==" appears outside the factory.

class AlphaClient:
    def complete(self, text, max_len):
        return {"output": {"text": f"alpha says: {text[:max_len]}"}}


class BetaClient:
    def chat(self, messages):
        if len(messages[-1]["content"]) > 20:
            raise ConnectionError("beta is overloaded")
        return [f"beta says: {messages[-1]['content']}"]

# Write your code below
