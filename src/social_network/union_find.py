"""Disjoint-set implementation by Juan González Arranz."""

from collections.abc import Iterable
from typing import Self

from .network import Edge


class User:
    """A disjoint-set node whose root tracks the component size."""

    def __init__(self) -> None:
        self.parent = self
        self.size = 1

    def find(self) -> Self:
        """Find the representative and compress the path to it."""
        if self.parent is not self:
            self.parent = self.parent.find()
        return self.parent

    def union(self, other: Self) -> Self:
        """Attach the smaller tree to the larger one."""
        left, right = self.find(), other.find()
        if left is not right:
            if left.size < right.size:
                left, right = right, left
            right.parent = left
            left.size += right.size
        return left


def components(edges: Iterable[Edge]) -> list[list[int]]:
    """Group user IDs by their final representative."""
    users: dict[int, User] = {}
    for left, right in edges:
        for identifier in (left, right):
            if identifier not in users:
                users[identifier] = User()
        users[left].union(users[right])

    groups: dict[User, list[int]] = {}
    for identifier, user in users.items():
        groups.setdefault(user.find(), []).append(identifier)
    return list(groups.values())
