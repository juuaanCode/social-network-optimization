"""Compare connectivity algorithms on Linux in fresh Python processes."""

import argparse
import json
import math
import os
import platform
import resource
import subprocess
import sys
from pathlib import Path
from statistics import median
from time import perf_counter_ns

from social_network import baseline, union_find
from social_network.network import open_network, read_network

ALGORITHMS = {"Baseline": baseline.components, "Union-Find": union_find.components}
DEFAULTS = [Path(f"testfiles/test{n}.txt") for n in (100, 1000, 5000, 2000000)]


def measure(path: Path, name: str) -> None:
    """Time materialization and component discovery separately."""
    components = ALGORITHMS[name]
    start = perf_counter_ns()
    edges, _ = read_network(path)
    parsed = perf_counter_ns()
    groups = components(edges)
    end = perf_counter_ns()
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(
        json.dumps(
            [(parsed - start) / 1e6, (end - parsed) / 1e6, peak / 1024, len(groups)]
        )
    )


def sample(path: Path, name: str, args: argparse.Namespace) -> list:
    """Stop after a timeout and suppress incomplete medians."""
    runs = []
    for _ in range(args.repeat):
        try:
            result = subprocess.run(
                [sys.executable, __file__, "--worker", name, str(path)],
                env={**os.environ, "PYTHONHASHSEED": str(args.seed)},
                timeout=args.timeout,
                check=True,
                capture_output=True,
                text=True,
            )
        except subprocess.TimeoutExpired:
            break
        except subprocess.CalledProcessError as error:
            raise RuntimeError(error.stderr or str(error)) from error
        runs.append(json.loads(result.stdout))
    return runs


def report(args: argparse.Namespace) -> str:
    """Build the table and speedup chart from the same samples."""
    cpu = next(
        (
            line.split(":", 1)[1].strip()
            for line in Path("/proc/cpuinfo").read_text().splitlines()
            if line.startswith("model name")
        ),
        platform.machine(),
    )
    lines = [
        "# Connectivity measurements",
        "",
        f"{cpu} · {platform.platform()} · Python {platform.python_version()}",
        "",
        f"Hash seed {args.seed} · {args.repeat} runs per case · {args.timeout:g} s timeout per process",
        "",
        "Medians for complete sets only. Speedup compares component time.",
        "",
        "| File | Users | Edges | Algorithm | Completed | Parse (ms) | Components (ms) | Peak RSS (MiB) |",
        "|---|---:|---:|---|---|---:|---:|---:|",
    ]
    speeds = []
    for path in args.paths:
        with open_network(path) as (edges, users):
            count = sum(1 for _ in edges)
        times = {}
        counts = set()
        for name in ALGORITHMS:
            runs = sample(path, name, args)
            counts.update(run[3] for run in runs)
            if len(counts) > 1:
                raise ValueError(f"Component counts differ for {path}")
            status = f"{len(runs)}/{args.repeat}"
            if len(runs) == args.repeat:
                parse, elapsed, rss, _ = map(median, zip(*runs))
                times[name] = elapsed
                cells = f"{parse:.4f} | {elapsed:.4f} | {rss:.1f}"
            else:
                status += f" (1 timeout, {args.repeat - len(runs) - 1} skipped)"
                cells = "— | — | —"
            lines.append(
                f"| {path.name} | {users:,} | {count:,} | {name} | {status} | {cells} |"
            )
        if len(times) == 2 and times["Union-Find"]:
            speeds.append((path.name, times["Baseline"] / times["Union-Find"]))
    lines.extend(["", "## Union-Find speedup over baseline", ""])
    if speeds:
        scale = max(value for _, value in speeds) or 1
        lines.append("```text")
        for label, value in speeds:
            bar = "█" * round(40 * value / scale)
            lines.append(f"{label:20} {bar} {value:.2f}×")
        lines.append("```")
    else:
        lines.append("No comparable completed runs.")
    return "\n".join(lines)


def main() -> None:
    """Print a Markdown report to standard output."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "paths", nargs="*", type=Path, default=DEFAULTS, help="network files"
    )
    parser.add_argument("--seed", type=int, default=42, help="Python hash seed")
    parser.add_argument("--timeout", type=float, default=20, help="seconds per worker")
    parser.add_argument(
        "--repeat", type=int, default=3, help="runs per algorithm (minimum 3)"
    )
    parser.add_argument("--worker", choices=ALGORITHMS, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        measure(args.paths[0], args.worker)
        return
    if sys.platform != "linux":
        parser.error("Linux is required for peak RSS in KiB")
    if args.repeat < 3 or not 0 <= args.seed < 2**32 or not 0 < args.timeout < math.inf:
        parser.error(
            "Require at least three runs, a uint32 seed and a positive finite timeout"
        )
    print(report(args))


if __name__ == "__main__":
    main()
