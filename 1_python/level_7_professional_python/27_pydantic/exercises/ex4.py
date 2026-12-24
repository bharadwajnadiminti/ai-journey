# Topic 27 - Exercise 4: Different kinds of answers
#
# What to do:
#   1. A model answers either with a tool call or with a final answer. Write the two models ToolCall(kind="tool", name, arguments) and FinalAnswer(kind="final", text).
#   2. Combine them into one type that decides by the field kind.
#   3. Write next_step(reply: str), which reads the reply and returns the right object.
#   4. Go through the replies and react differently to each kind.
#   5. A reply with an unknown kind must give an understandable error.
#
# Hints:
#   - Annotated[ToolCall | FinalAnswer, Field(discriminator="kind")]
#   - TypeAdapter(Step).validate_json(reply) works for types that aren't a class.
#
# You're done when:
#   - The first two replies are recognised, and the third gives an error that names "tool" and "final".

replies = [
    '{"kind": "tool", "name": "search", "arguments": {"query": "leave"}}',
    '{"kind": "final", "text": "You get 24 days."}',
    '{"kind": "maybe", "text": "Hm."}',
]

# Write your code below
