"""Command-line interface for the CSV data profiler.

Usage:
    python cli.py sample_data/customers.csv
    python cli.py data.csv --json report.json
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict

import pandas as pd

from dataprofiler import profile_dataframe


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Profile a CSV file's data quality (types, nulls, outliers)."
    )
    parser.add_argument("csv_path", help="Path to a CSV file")
    parser.add_argument("--json", help="Write the full profile to this JSON path")
    args = parser.parse_args(argv)

    try:
        df = pd.read_csv(args.csv_path)
    except FileNotFoundError:
        print(f"File not found: {args.csv_path}")
        return 2

    profile = profile_dataframe(df)
    print(profile.summary())

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(asdict(profile), fh, indent=2)
        print(f"\nFull profile written to {args.json}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
