# Topic 4 - Exercise 4: A collection of chunks
#
# What to do:
#   1. Write a class ChunkCollection that's created from a list of texts.
#   2. Make these work: len(c), c[0], c[-1], "some text" in c, a for loop, c == other, and c + other, which gives a new collection.
#   3. A slice such as c[1:3] returns a collection again and not a list.
#   4. Add a static method clean(text) that removes extra spaces, and a class method from_text(text, size) that cleans a text and cuts it into chunks of `size` words.
#   5. Write a mixin LogMixin. Its __init__ prints how many texts there are and then calls super().__init__(texts). Create class LoggedCollection(LogMixin, ChunkCollection) with nothing but pass in it.
#   6. Before you run it, write in a comment in which order Python searches the classes of LoggedCollection. Then check it with __mro__.
#
# Hints:
#   - With a slice, __getitem__ receives a slice object. isinstance(position, slice) tells you.
#   - In from_text, create the object with cls(...) and not with ChunkCollection(...). Why? The last point below shows it.
#   - c == "text" shouldn't crash. Return NotImplemented for types that you don't know.
#
# You're done when:
#   - ChunkCollection.from_text(text, 4) has 3 chunks, and the first one is "RAG adds documents to".
#   - type(c[1:3]).__name__ is ChunkCollection.
#   - type(LoggedCollection.from_text(text, 4)).__name__ is LoggedCollection.

text = "RAG  adds documents to the prompt   before the model writes its answer"

# Write your code below
