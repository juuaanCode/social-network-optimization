"""Original list-based traversal by Juan González Arranz."""

from .network import Edge


def components(edges: list[Edge]) -> list[list[int]]:
    """Scan all edges for each user, using an explicit traversal stack."""
    seen: set[int] = set()
    groups = []
    for pair in edges:
        for start in pair:
            if start in seen:
                continue
            seen.add(start)
            pending = [start]
            group = []
            while pending:
                user = pending.pop()
                group.append(user)
                for left, right in edges:
                    if left == user:
                        neighbor = right
                    elif right == user:
                        neighbor = left
                    else:
                        continue
                    if neighbor not in seen:
                        seen.add(neighbor)
                        pending.append(neighbor)
            groups.append(group)
    return groups
