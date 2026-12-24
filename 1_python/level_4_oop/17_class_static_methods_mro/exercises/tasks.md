# Exercises for Topic 17: Class methods, static methods and the MRO

[Back to the notes](../notes.md) · [All topics](../../../README.md)

Write your code directly in the files. Run them from inside this folder, for example with `python ex1.py`. Read the hints only after you've tried for ten minutes.

| Exercise | Topic | File | Status |
|---|---|---|---|
| Exercise 1 | Several constructors | [`ex1.py`](ex1.py) | to do |
| Exercise 2 | Mixins and the MRO | [`ex2.py`](ex2.py) | to do |
| Exercise 3 | Which kind of method? | [`ex3.py`](ex3.py) | to do |
| Exercise 4 | Predict the order | [`ex4.py`](ex4.py) | to do |
| Bonus | Tools that register themselves | [`bonus.py`](bonus.py) | to do |

---

## Exercise 1: Several constructors

**File:** [`ex1.py`](ex1.py)

1. Write a dataclass ModelConfig(model, temperature=0.2, max_tokens=500).
2. Add the class methods from_dict, from_json and from_env.
3. Unknown keys raise a ValueError that names them.
4. Create a subclass StrictConfig and show that StrictConfig.from_dict(...) returns a StrictConfig.

**Hints**

- The class methods can call each other: from_json reads the text and passes the dict to from_dict.
- set(data) - set(cls.__dataclass_fields__) gives you the unknown keys.

**You're done when**

- {"model": "small", "temprature": 0.5} gives an error that names "temprature".

---

## Exercise 2: Mixins and the MRO

**File:** [`ex2.py`](ex2.py)

1. Write TimingMixin and RetryMixin for a class with generate(prompt). Each one calls super().generate(prompt).
2. Combine them: class A(TimingMixin, RetryMixin, SlowModel) and class B(RetryMixin, TimingMixin, SlowModel).
3. Print the names in the MRO of both classes.
4. Call both, and explain in a comment what changes in the measured time.

**Hints**

- [c.__name__ for c in A.__mro__]
- Which of the two is outside, and what does it measure as a result?

**You're done when**

- For A there's one measured time that includes the failed attempt. For B, every attempt is measured separately.

---

## Exercise 3: Which kind of method?

**File:** [`ex3.py`](ex3.py)

1. In the class below, all the methods are normal methods. Decide for each one: normal, class method or static method.
2. Rewrite the class.
3. Write one sentence per method that gives the reason.
4. Call each method in the way that suits it, with the class or with an object.

**Hints**

- Does the method use self at all? Does it create an object?

**You're done when**

- One normal method, one class method, one static method and one class method that changes a class attribute.

---

## Exercise 4: Predict the order

**File:** [`ex4.py`](ex4.py)

1. For each class below, write in a comment what who() returns, and in which order the classes are searched.
2. Then check it with print and __mro__.
3. Create a class for which Python can't find an order, and copy the error message into a comment.

**Hints**

- A class always comes before its parents, and the order in the brackets is kept.
- For part 3: class X(Base, Left)

**You're done when**

- All the predictions are checked, and you can explain the error in one sentence.

---

## Bonus: Tools that register themselves

**File:** [`bonus.py`](bonus.py)

1. Write a base class Tool with a dict registry as a class attribute.
2. Every subclass is entered into it automatically under its attribute name, as soon as it's defined.
3. Write the class method Tool.create(name), which returns an object of the right class. Unknown names give a helpful error.
4. Write two tools with a method run(text) and use them only through Tool.create.
5. A second tool with the same name raises a ValueError when it's defined.

**Hints**

- __init_subclass__(cls, **kwargs) is called for each new subclass. Don't forget super().__init_subclass__(**kwargs).

**You're done when**

- Adding a third tool needs no change in Tool.
