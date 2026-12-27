"""Original list-based traversal by Juan González Arranz."""

from .network import Edge


def visit(user: int, edges: list[Edge], group: list[int]) -> None:
    """Recursively scan the edge list for unvisited neighbors."""
    for left, right in edges:
        if user == left and right not in group:
            group.append(right)
            visit(right, edges, group)
        if user == right and left not in group:
            group.append(left)
            visit(left, edges, group)


def components(edges: list[Edge]) -> list[list[int]]:
    """Collect connected components in discovery order."""
    users: list[int] = []
    for pair in edges:
        for user in pair:
            if user not in users:
                users.append(user)
    assigned: list[int] = []
    groups = []
    for user in users:
        if user not in assigned:
            group = [user]
            visit(user, edges, group)
            groups.append(group)
            assigned.extend(group)
    return groups
