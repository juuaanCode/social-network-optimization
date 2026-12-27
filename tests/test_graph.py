"""Both scripts read two counts then integer pairs. Extra files contain pairs only."""

from collections import defaultdict
from itertools import combinations

import pytest

import optimized
import original_unoptimized as baseline


@pytest.fixture(params=[baseline, optimized])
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
    if script is baseline:
        groups = script.crear_grumos(edges, script.crear_usr(edges))
        assert set(map(frozenset, groups)) == expected
        return script.ordenacion_seleccion(groups, target, count)

    network = script.Grumos(edges, count)
    groups = network.getListaGrumos()
    # Each stored union result corresponds to one input pair.
    members = defaultdict(set)
    for pair, user in zip(edges, network.usuarios, strict=True):
        members[user.buscar()].update(pair)
    assert set(map(frozenset, members.values())) == expected
    assert len(groups) == len(expected)
    assert set(groups) == set(members)
    assert all(root.tamano == len(members[root]) for root in groups)
    return groups, script.ordenacion_seleccion(groups, target, count)


GRAPH = [(7, 9), (50, 60), (60, 70), (101, 101), (2, 4), (4, 6), (6, 8)]


@pytest.mark.parametrize(
    "edges,target,minimum",
    [
        (GRAPH, 85, 2),
        (GRAPH, 40, 0),
        (GRAPH, 0, 0),
        ([(1, 2), (3, 2)], 100, 0),
        ([(77, 77)], 100, 0),
        ([(1, 900000), (1, 900000), (900000, 1), (2, 3), (4, 5)], 100, 2),
    ],
)
def test_minimum_plan(script, edges, target, minimum):
    groups, last = select(script, edges, target)
    pairs = script.nuevas_relaciones(groups, last)
    extra = [tuple(int(str(user)) for user in pair) for pair in pairs]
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
    _, last = select(script, GRAPH, 100)
    assert last == 3


def test_extra_file_round_trip(script, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    network = tmp_path / "network.txt"
    network.write_text("10\n7\n" + "\n".join(f"{a} {b}" for a, b in GRAPH))

    def run(extra):
        answers = iter([str(network), extra, "85"])
        monkeypatch.setattr("builtins.input", lambda prompt: next(answers))
        script.main()
        return capsys.readouterr().out

    output = run("")
    saved = tmp_path / "extra.txt"
    rows = saved.read_text().splitlines()
    assert len(rows) == 2
    for row in rows:
        a, b = row.split()
        assert f"{a} <-> {b}" in output
    edges, count = script.lectura_ficheros(network, saved)
    assert count == 10
    assert edges == [list(pair) for pair in GRAPH] + [
        list(map(int, row.split())) for row in rows
    ]
    assert max(map(len, partition(edges))) == 9
    assert "<->" not in run(str(saved))


@pytest.mark.parametrize("count", [0, 4])
def test_zero_edge_input(script, tmp_path, count):
    path = tmp_path / "empty.txt"
    path.write_text(f"{count}\n0\n")
    assert script.lectura_ficheros(path, "") == ([], count)


@pytest.mark.parametrize(
    "data", ["", "2", "x\n0", "2\nx", "-1\n0", "2\n-1", "2\n1", "2\n0\n1 2"]
)
def test_invalid_header(script, tmp_path, data):
    path = tmp_path / "invalid.txt"
    path.write_text(data)
    with pytest.raises(ValueError):
        script.lectura_ficheros(path, "")


@pytest.mark.parametrize("target", [-1, 101, float("nan"), float("inf"), float("-inf")])
def test_invalid_percentage(script, target):
    with pytest.raises(ValueError):
        select(script, GRAPH, target)
