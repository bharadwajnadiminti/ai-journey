# Exercises for Topic 26: Testing with pytest

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Find three bugs with tests | [`ex1_cleaner.py`](ex1_cleaner.py), [`test_ex1.py`](test_ex1.py) | to do |
| Exercise 2 | Many cases, one test | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | A fake model that remembers | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Tests with files | [`ex4.py`](ex4.py) | to do |
| Bonus | First the test, then the code | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Find three bugs with tests

**File:** [`ex1_cleaner.py`](ex1_cleaner.py), [`test_ex1.py`](test_ex1.py)

Write tests for a module that contains three bugs. Repair it only after your tests have found them.

The full task, with all the details and the starting data, is in the file.

---

## Exercise 2: Many cases, one test

**File:** [`ex2.py`](ex2.py)

1. Write tests for parse_score with @pytest.mark.parametrize: at least 6 valid cases and 5 invalid ones.
2. Every case gets a readable name with pytest.param(..., id="...").
3. For the invalid ones, also check that the message contains the original text.
4. Two of your cases should show behaviour that surprised you. Say in a comment whether it's a bug.
5. Save your tests in this file and start them with: pytest -q ex2.py

**Hints**

- What happens with "4,5", "5/5", "nan" and "-0"?
- pytest.raises(ValueError, match=...) expects a regular expression. re.escape helps.

**You're done when**

- pytest -v shows a readable name for every case.

---

## Exercise 3: A fake model that remembers

**File:** [`ex3.py`](ex3.py)

1. Write a class FakeModel(answers). generate(prompt) returns the prepared answers one after the other and remembers all the prompts.
2. If an answer is an exception, it's raised.
3. Write a fixture that delivers a FakeModel, and at least 5 tests for the function below.
4. Test: a normal answer, an empty question without a call, a repeated attempt after a timeout, giving up after 3 attempts, and that the question is in the prompt.
5. No test may take longer than 0.1 seconds.

**Hints**

- The function waits with a sleep that's passed in. In the test, pass in list.append and check the waiting times.

**You're done when**

- pytest -q ex3.py shows at least 5 passed in well under a second.

---

## Exercise 4: Tests with files

**File:** [`ex4.py`](ex4.py)

1. Write tests for the two functions with tmp_path, so that nothing is written to your own folder.
2. Cases: write and read again, an empty list, a broken line in the middle, a missing file, Hindi characters.
3. Write a fixture results_file that already contains two results.
4. One of your tests should fail because of a real weakness in the code. Repair it.

**Hints**

- The files are opened without encoding. When does this cause trouble?
- What should happen with a broken line? Decide, and write it into the docstring.

**You're done when**

- All the tests pass, and git status shows no new files except for your code.

---

## Bonus: First the test, then the code

**File:** [`bonus.py`](bonus.py)

1. Write a function truncate(messages, max_tokens) for a chat history, and write the tests BEFORE the code.
2. Rules: the system message always stays. After that, as many of the newest messages as possible. One token is 4 characters, rounded up. The order stays the same. If even the system message doesn't fit, there's a ValueError.
3. Work in small steps: one test, see it fail, write just enough code, next test.
4. Note after each step in a comment what you added.
5. At the end, check with random inputs that the limit is never exceeded.

**Hints**

- Go through the messages from the back.
- random.seed(0) makes the random test repeatable.

**You're done when**

- At least 7 tests, and you've seen each of them fail once.
