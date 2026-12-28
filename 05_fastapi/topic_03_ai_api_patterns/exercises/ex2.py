# Topic 3 - Exercise 2: Stream an answer
#
# POST /ask/stream with the events: sources, token, done, error
#
# 1. Input and budget are checked BEFORE the stream begins (422 and 429 as normal status codes).
# 2. First sources, then the tokens, at the end done with the number of characters and the duration.
# 3. If the model breaks off: error with a code. No done afterwards.
# 4. In every case, what was written so far is stored, with the status completed, failed or cancelled.
# 5. A client parse_sse(lines) turns the lines back into (event, data) pairs.
# Tests: complete answer, breaking off in the middle, text with line breaks, budget used up,
# client leaves after the second piece (call the generator directly and close it with aclose()).

# Write your code below
