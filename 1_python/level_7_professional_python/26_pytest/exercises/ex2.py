# Topic 26 - Exercise 2: Many cases, one test
#
# What to do:
#   1. Write tests for parse_score with @pytest.mark.parametrize: at least 6 valid cases and 5 invalid ones.
#   2. Every case gets a readable name with pytest.param(..., id="...").
#   3. For the invalid ones, also check that the message contains the original text.
#   4. Two of your cases should show behaviour that surprised you. Say in a comment whether it's a bug.
#   5. Save your tests in this file and start them with: pytest -q ex2.py
#
# Hints:
#   - What happens with "4,5", "5/5", "nan" and "-0"?
#   - pytest.raises(ValueError, match=...) expects a regular expression. re.escape helps.
#
# You're done when:
#   - pytest -v shows a readable name for every case.

def parse_score(text):
    """Turn '4/5', '4' or ' 4.0 ' into a float between 0 and 5."""
    value = float(text.strip().split("/")[0])
    if not 0 <= value <= 5:
        raise ValueError(f"score out of range: {text}")
    return value

# Write your code below
