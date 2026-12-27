"""Command-line interface for both connectivity algorithms."""

import argparse
from decimal import Decimal, InvalidOperation
from pathlib import Path

from . import baseline, union_find
from .network import open_network, plan, read_network


def main(argv: list[str] | None = None) -> None:
    """Print proposed edges and optionally save them for reuse."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("network", type=Path, help="network file with two counts")
    parser.add_argument("--target", required=True, help="percentage from 0 to 100")
    parser.add_argument(
        "--algorithm",
        choices=("baseline", "optimized"),
        default="optimized",
        help="component algorithm (default: optimized)",
    )
    parser.add_argument(
        "--extra-edges", type=Path, help="additional pairs without a header"
    )
    parser.add_argument(
        "--output", type=Path, help="save proposed pairs without a header"
    )
    args = parser.parse_args(argv)
    try:
        try:
            target = Decimal(args.target)
        except InvalidOperation as error:
            raise ValueError("Expected a numeric target") from error
        if args.algorithm == "baseline":
            edges, users = read_network(args.network, args.extra_edges)
            groups = baseline.components(edges)
        else:
            with open_network(args.network, args.extra_edges) as (stream, users):
                groups = union_find.components(stream)
        pairs = plan(groups, target, users)
        if args.output:
            if args.output.exists() and any(
                args.output.samefile(path)
                for path in (args.network, args.extra_edges)
                if path
            ):
                raise ValueError("Output must differ from input files")
            args.output.write_text(
                "".join(f"{a} {b}\n" for a, b in pairs), encoding="utf-8"
            )
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Additional connections needed: {len(pairs)}")
    for left, right in pairs:
        print(f"{left} <-> {right}")


if __name__ == "__main__":
    main()
