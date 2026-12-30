# Topic 4 - Bonus: Hard trees
#
# Write your code in place of the three dots, and keep the names.

class Twitter:
    def __init__(self):
        ...

    def post(self, user: int, tweet: int) -> None:
        ...

    def feed(self, user: int) -> list[int]:
        """The 10 newest tweets of this user and of everybody they follow, the newest first."""
        ...

    def follow(self, user: int, other: int) -> None:
        ...

    def unfollow(self, user: int, other: int) -> None:
        ...
