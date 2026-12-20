# Lesson 5 - Ex 4: Swappable fake LLMs (inheritance, super(), polymorphism)
#
#   class BaseLLM:
#       __init__(self, name)            store name, and start self.calls at 0
#       generate(self, prompt)          raise NotImplementedError
#       ask(self, prompt)               add 1 to self.calls, then return self.generate(prompt)
#       __repr__                        e.g. "EchoLLM(name='echo-1', calls=2)"  (use type(self).__name__)
#
#   class EchoLLM(BaseLLM):             generate returns "echo: " + prompt
#
#   class KeywordLLM(BaseLLM):
#       __init__(self, name, answers)   call super().__init__(name), then store answers (a dict)
#       generate(self, prompt)          return the answer for the first keyword found in the
#                                       lower-cased prompt, else "I don't know"
#
#   class PoliteLLM(EchoLLM):           generate returns the parent's answer + " Hope that helps!"
#                                       (use super().generate(prompt))
#
# Then:
#   1. Make one of each (use the `answers` dict below for KeywordLLM).
#   2. In ONE loop over all models, ask each of them every question in `questions`,
#      printing  "<model name> | <question> -> <answer>".
#   3. Print each model (uses __repr__) to show its call count.
#   4. Show isinstance(polite_model, EchoLLM) and isinstance(polite_model, BaseLLM).
#   5. Try BaseLLM("base").ask("hi") inside try/except NotImplementedError and print a message.
#
# Hints:
#   - The loop never checks which kind of model it has. That's polymorphism.
#   - type(self).__name__ gives the class name as a string, even inside the base class.

answers = {"rag": "Retrieval-augmented generation.", "lora": "A cheap fine-tuning method."}
questions = ["What is RAG?", "Explain LoRA", "What is MCP?"]

# Write your code below

