"""Compare staffing policies over a common range of seeds."""

import argparse
import csv
import json
import sys
from dataclasses import asdict, dataclass
from typing import Iterator

from .main import build_default_simulation


@dataclass(frozen=True)
class Result:
    seed: int
    assigned: int
    weeks: int
    release_week: int | None
    first_negative_week: int | None
    end_cash: int


def compare(runs: int = 100, weeks: int = 52, seed: int = 0) -> Iterator[Result]:
    """Run two assignments per seed. All three employees stay on payroll."""
    if runs < 1 or weeks < 1:
        raise ValueError("runs and weeks must be positive")
    for start in range(seed, seed + runs):
        for assigned in (2, 3):
            sim = build_default_simulation(seed=start)
            sim.studio.projects[0].assigned_employees = sim.studio.employees[:assigned]
            release = negative = None
            for week in range(1, weeks + 1):
                sim.run_step()
                if release is None and sim.studio.finished_projects:
                    release = week
                if negative is None and sim.studio.cash < 0:
                    negative = week
            yield Result(start, assigned, weeks, release, negative, sim.studio.cash)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=100, help="Number of seed pairs")
    parser.add_argument("--weeks", type=int, default=52)
    parser.add_argument("--seed", type=int, default=0, help="First seed")
    parser.add_argument("--format", choices=("csv", "json"), default="csv")
    args = parser.parse_args()
    if min(args.runs, args.weeks) < 1:
        parser.error("runs and weeks must be positive")
    rows = (asdict(row) for row in compare(args.runs, args.weeks, args.seed))
    if args.format == "json":
        print(json.dumps(list(rows)))
    else:
        writer = csv.DictWriter(
            sys.stdout, fieldnames=list(Result.__annotations__), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
