"""Both algorithms read two counts then integer pairs. Extra files contain pairs only."""

from collections import defaultdict
from itertools import combinations
from random import Random

import pytest

from social_network import baseline, union_find
from social_network.__main__ import main
from social_network.network import plan, read_network


@pytest.fixture(params=[baseline, union_find])
def script(request):
    return request.param


def partition(edges):
    """Independent traversal over the IDs actually present in the input."""
    neighbors = defaultdict(set)
    for left, right in edges:
        neighbors[left].add(right)
        neighbors[right].add(left)
    unseen = set(neighbors)
    groups = set()
    while unseen:
        pending = [unseen.pop()]
        group = set(pending)
        while pending:
            for vertex in neighbors[pending.pop()] & unseen:
                unseen.remove(vertex)
                group.add(vertex)
                pending.append(vertex)
        groups.add(frozenset(group))
    return groups


def select(script, edges, target):
    expected = partition(edges)
    count = sum(map(len, expected))
    groups = script.components(edges)
    assert set(map(frozenset, groups)) == expected
    assert len(groups) == len(expected)
    assert sum(map(len, groups)) == count
    return plan(groups, target, count)


GRAPH = [(7, 9), (50, 60), (60, 70), (101, 101), (2, 4), (4, 6), (6, 8)]


@pytest.mark.parametrize(
    "edges,target,minimum",
    [
        (GRAPH, 85, 2),
        (GRAPH, 100, 3),
        (GRAPH, 40, 0),
        (GRAPH, 0, 0),
        ([(1, 2), (3, 2)], 100, 0),
        ([(77, 77)], 100, 0),
        ([(1, 900000), (1, 900000), (900000, 1), (2, 3), (4, 5)], 100, 2),
    ],
)
def test_minimum_plan(script, edges, target, minimum):
    extra = select(script, edges, target)
    assert len(extra) == minimum
    vertices = set().union(*partition(edges))
    assert all(a in vertices and b in vertices for a, b in extra)

    def reaches(additions):
        largest = max(map(len, partition(edges + list(additions))))
        return 100 * largest >= target * len(vertices)

    assert reaches(extra)
    for size in range(minimum):
        plans = combinations(combinations(vertices, 2), size)
        assert not any(reaches(plan) for plan in plans)


def test_full_coverage_includes_singleton(script):
    assert len(select(script, GRAPH, 100)) == 3


def test_extra_file_round_trip(script, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    network = tmp_path / "network.txt"
    network.write_text("10\n7\n" + "\n".join(f"{a} {b}" for a, b in GRAPH))

    def run(extra):
        args = [str(network), "--target", "85"]
        if script is baseline:
            args.extend(["--algorithm", "baseline"])
        if extra:
            args.extend(["--extra-edges", extra])
        else:
            args.extend(["--output", "extra.txt"])
        main(args)
        return capsys.readouterr().out

    output = run("")
    saved = tmp_path / "extra.txt"
    rows = saved.read_text().splitlines()
    assert len(rows) == 2
    for row in rows:
        a, b = row.split()
        assert f"{a} <-> {b}" in output
    edges, count = read_network(network, saved)
    assert count == 10
    assert edges == GRAPH + [tuple(map(int, row.split())) for row in rows]
    assert max(map(len, partition(edges))) == 9
    assert "<->" not in run(str(saved))


@pytest.mark.parametrize("count", [0, 4])
def test_zero_edge_input(tmp_path, count):
    path = tmp_path / "empty.txt"
    path.write_text(f"{count}\n0\n")
    assert read_network(path) == ([], count)


@pytest.mark.parametrize(
    "data", ["", "2", "x\n0", "2\nx", "-1\n0", "2\n-1", "2\n1", "2\n0\n1 2"]
)
def test_invalid_header(tmp_path, data):
    path = tmp_path / "invalid.txt"
    path.write_text(data)
    with pytest.raises(ValueError):
        read_network(path)


@pytest.mark.parametrize("target", [-1, 101, float("nan"), float("inf"), float("-inf")])
def test_invalid_percentage(script, target):
    with pytest.raises(ValueError):
        select(script, GRAPH, target)


@pytest.mark.parametrize(
    "args", [[], ["--target", "nan"], ["--target", "85", "--algorithm", "unknown"]]
)
def test_cli_usage_errors(tmp_path, args, capsys):
    path = tmp_path / "network"
    path.write_text("2\n1\n1 2\n")
    with pytest.raises(SystemExit) as error:
        main([str(path), *args])
    assert error.value.code == 2
    assert "error:" in capsys.readouterr().err


@pytest.mark.parametrize("row", ["1", "1 2 3", "x 2"])
def test_invalid_pair(tmp_path, row):
    path = tmp_path / "network"
    path.write_text(f"2\n1\n{row}\n")
    with pytest.raises(ValueError, match="two integer"):
        read_network(path)


def test_output_cannot_replace_input(tmp_path):
    path = tmp_path / "network"
    data = "2\n1\n1 2\n"
    path.write_text(data)
    with pytest.raises(SystemExit):
        main([str(path), "--target", "85", "--output", str(path)])
    assert path.read_text() == data


@pytest.mark.parametrize("algorithm", ["baseline", "optimized"])
def test_unnamed_users(tmp_path, capsys, algorithm):
    path = tmp_path / "network"
    args = [str(path), "--algorithm", algorithm, "--target"]
    path.write_text("0\n0\n")
    main([*args, "100"])
    path.write_text("4\n0\n")
    main([*args, "25"])
    path.write_text("4\n1\n90 20\n")
    main([*args, "50"])
    assert capsys.readouterr().out.count("needed: 0") == 3
    with pytest.raises(SystemExit):
        main([*args, "50.00000000000000001"])
    assert "2 isolated users have no IDs" in capsys.readouterr().err
    extra = tmp_path / "named"
    extra.write_text("77 77\n3 3\n")
    main([*args, "100", "--extra-edges", str(extra)])
    assert "20 <-> 3\n3 <-> 77" in capsys.readouterr().out


def test_excess_ids():
    with pytest.raises(ValueError, match="More distinct"):
        plan([[1, 2]], 0, 1)


def test_decimal_boundary():
    groups = [
        list(range(29)),
        list(range(29, 58)),
        list(range(58, 87)),
        list(range(87, 100)),
    ]
    assert plan(groups, 29, 100) == []


def test_long_path():
    edges = [(i, i + 1) for i in range(1500)]
    assert baseline.components(edges) == [list(range(1501))]


def test_seeded_graphs():
    rng = Random(2026)
    for _ in range(100):
        ids = rng.sample(range(10000), rng.randint(1, 20))
        edges = [(i, i) for i in ids]
        edges.extend(tuple(rng.choices(ids, k=2)) for _ in range(rng.randrange(30)))
        target = rng.randrange(101)
        expected = select(baseline, edges, target)
        rng.shuffle(edges)
        assert select(union_find, edges, target) == expected
        sizes = sorted(map(len, partition(edges)), reverse=True)
        assert sum(sizes[: len(expected)]) * 100 < target * len(ids) or not expected
        assert max(map(len, partition(edges + expected))) * 100 >= target * len(ids)
