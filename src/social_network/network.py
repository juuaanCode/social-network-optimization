"""Read network files and plan connections between components."""

import itertools
from pathlib import Path

type Edge = tuple[int, int]


def parse_edge(line: str) -> Edge:
    """Parse one undirected edge."""
    try:
        left, right = line.split()
        return int(left), int(right)
    except ValueError as error:
        raise ValueError(f"Expected two integer user IDs, got {line!r}") from error


def read_network(path: Path, extra: Path | None = None) -> tuple[list[Edge], int]:
    """Read the counted network followed by optional headerless pairs."""
    lines = path.read_text(encoding="utf-8").splitlines()
    try:
        users, connections = map(int, lines[:2])
    except ValueError as error:
        raise ValueError("Expected integer user and connection counts") from error
    if users < 0 or connections != len(lines) - 2:
        raise ValueError("Invalid user count or inconsistent connection count")
    edges = [parse_edge(line) for line in lines[2:]]
    if extra is not None:
        with extra.open(encoding="utf-8") as stream:
            edges.extend(parse_edge(line) for line in stream)
    return edges, users


def plan(groups: list[list[int]], target: float, users: int) -> list[Edge]:
    """Join consecutive components in descending order of size."""
    if not 0 <= target <= 100:
        raise ValueError("Target must be a percentage between 0 and 100")
    if not groups or users <= 0:
        raise ValueError("Planning requires a nonempty network")
    ordered = sorted(groups, key=len, reverse=True)
    covered = len(ordered[0])
    pairs = []
    for previous, current in itertools.pairwise(ordered):
        if covered / users * 100 >= target:
            break
        pairs.append((previous[0], current[0]))
        covered += len(current)
    if covered / users * 100 < target:
        raise ValueError("Cannot reach the target with the available user IDs")
    return pairs
