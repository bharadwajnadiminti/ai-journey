# Topic 7 - Exercise 2, part 2: write the tests (pytest, raises, parametrize, fixtures)
#
# Run them from this folder with:   pytest -q test_ex2.py
#
# Write tests for all three functions in ex2_cleaner.py. The docstrings say what's RIGHT.
#
#   1. normalise       one test with @pytest.mark.parametrize and at least 5 cases.
#                      Think of tabs, line breaks and three spaces in a row.
#   2. chunk_words     - the example from the docstring
#                      - a text that's shorter than one chunk
#                      - an empty text
#                      - both error cases, with pytest.raises
#                      - overlap equal to size. Use match="overlap" in pytest.raises, so that
#                        the test only accepts the RIGHT error message.
#   3. accuracy        - everything right, half right, different upper and lower case
#                      - empty lists
#   4. A fixture eval_file(tmp_path) that writes a small JSONL file with 3 cases, and a test
#      that reads it, calls accuracy, and checks the result.
#
# Then:
#   1. Run the tests BEFORE you fix anything. At least three have to fail.
#      Write in a comment here which bugs they found.
#   2. Fix the bugs in ex2_cleaner.py, one at a time. After each fix, run the tests again.
#   3. For one of the bugs, use breakpoint() instead of print to look at the values. Write in a
#      comment which commands you used and what you saw.
#   4. In the end, everything is green.
#
# Hints:
#   - Import with:  from ex2_cleaner import accuracy, chunk_words, normalise
#   - With floats, compare using pytest.approx(0.5) instead of ==.

# Write your tests below

