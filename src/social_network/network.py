"""Read network files and plan connections between components."""

import itertools
import math
from collections.abc import Iterator
from contextlib import contextmanager
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import TextIO

type Edge = tuple[int, int]


def parse_edge(line: str) -> Edge:
    """Parse one undirected edge."""
    try:
        left, right = line.split()
        return int(left), int(right)
    except ValueError as error:
        raise ValueError(f"Expected two integer user IDs, got {line!r}") from error


def _edges(stream: TextIO, connections: int, extra: Path | None) -> Iterator[Edge]:
    """Validate the base count before reading any extra edges."""
    count = 0
    for count, line in enumerate(stream, 1):
        if count > connections:
            raise ValueError("Inconsistent connection count")
        yield parse_edge(line)
    if count != connections:
        raise ValueError("Inconsistent connection count")
    if extra is not None:
        with extra.open(encoding="utf-8") as additions:
            for line in additions:
                yield parse_edge(line)


@contextmanager
def open_network(
    path: Path, extra: Path | None = None
) -> Iterator[tuple[Iterator[Edge], int]]:
    """Consume the edge iterator inside the context to validate the counts."""
    with path.open(encoding="utf-8") as stream:
        try:
            users = int(stream.readline())
            connections = int(stream.readline())
        except ValueError as error:
            raise ValueError("Expected integer user and connection counts") from error
        if users < 0 or connections < 0:
            raise ValueError("Counts must be nonnegative")
        yield _edges(stream, connections, extra), users


def read_network(path: Path, extra: Path | None = None) -> tuple[list[Edge], int]:
    """Materialize the edge list for repeated traversal."""
    with open_network(path, extra) as (edges, users):
        return list(edges), users


def plan(groups: list[list[int]], target: float | Decimal, users: int) -> list[Edge]:
    """Join the shortest prefix of largest components that covers the target."""
    percentage = Decimal(str(target))
    if not percentage.is_finite() or not 0 <= percentage <= 100:
        raise ValueError("Target must be a percentage between 0 and 100")
    known = sum(map(len, groups))
    if known > users:
        raise ValueError("More distinct user IDs than declared users")
    required = math.ceil(Fraction(percentage) * users / 100)
    if required <= 1:
        return []
    if required > known:
        raise ValueError(
            f"Cannot propose connections: {users - known} isolated users have no IDs in the input"
        )

    ordered = sorted(groups, key=lambda group: (-len(group), min(group)))
    covered = len(ordered[0])
    pairs = []
    for previous, current in itertools.pairwise(ordered):
        if covered >= required:
            break
        pairs.append((min(previous), min(current)))
        covered += len(current)
    return pairs
