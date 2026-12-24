# Topic 17 - Exercise 4: Predict the order
#
# What to do:
#   1. For each class below, write in a comment what who() returns, and in which order the classes are searched.
#   2. Then check it with print and __mro__.
#   3. Create a class for which Python can't find an order, and copy the error message into a comment.
#
# Hints:
#   - A class always comes before its parents, and the order in the brackets is kept.
#   - For part 3: class X(Base, Left)
#
# You're done when:
#   - All the predictions are checked, and you can explain the error in one sentence.

class Base:
    def who(self):
        return "Base"


class Left(Base):
    def who(self):
        return "Left > " + super().who()


class Right(Base):
    def who(self):
        return "Right > " + super().who()


class Both(Left, Right):
    pass


class Reversed(Right, Left):
    def who(self):
        return "Reversed > " + super().who()

# Write your code below
