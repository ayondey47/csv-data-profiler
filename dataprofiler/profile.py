"""Data-quality profiling core, built on pandas.

Given any tabular dataset, produce the kind of first-pass data-quality report an
analyst writes before trusting a file: per-column types, missing-value rates,
cardinality, numeric summary statistics, and an IQR-based outlier count, plus
dataset-level row/column counts and duplicate detection.

The goal is to surface the problems that quietly break downstream analysis —
columns that are 40% null, a "numeric" field stored as text, an ID column with
duplicates — in one glance.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd
from pandas.api import types as ptypes


@dataclass
class ColumnProfile:
    """Quality profile for a single column."""

    name: str
    dtype: str
    count: int
    missing: int
    missing_pct: float
    unique: int
    is_numeric: bool
    stats: dict = field(default_factory=dict)   # numeric: min/max/mean/std/outliers
    top_values: dict = field(default_factory=dict)  # non-numeric: value -> count


@dataclass
class DatasetProfile:
    """Quality profile for an entire dataset."""

    rows: int
    columns: int
    duplicate_rows: int
    total_missing: int
    column_profiles: list[ColumnProfile]

    def summary(self) -> str:
        lines = [
            f"Rows: {self.rows}   Columns: {self.columns}   "
            f"Duplicate rows: {self.duplicate_rows}   Total missing: {self.total_missing}",
            "",
            f"{'column':<20} {'dtype':<10} {'miss%':>6} {'unique':>7}  detail",
            "-" * 72,
        ]
        for c in self.column_profiles:
            if c.is_numeric and c.stats:
                detail = (f"min={c.stats['min']:.2f} max={c.stats['max']:.2f} "
                          f"mean={c.stats['mean']:.2f} outliers={c.stats['outliers']}")
            else:
                top = ", ".join(f"{k}({v})" for k, v in list(c.top_values.items())[:3])
                detail = f"top: {top}" if top else ""
            lines.append(
                f"{c.name[:20]:<20} {c.dtype[:10]:<10} {c.missing_pct:>5.1f}% "
                f"{c.unique:>7}  {detail}"
            )
        return "\n".join(lines)


def _iqr_outlier_count(series: pd.Series) -> int:
    """Count values outside the 1.5*IQR Tukey fences."""
    clean = series.dropna()
    if len(clean) < 4:
        return 0
    q1, q3 = clean.quantile(0.25), clean.quantile(0.75)
    iqr = q3 - q1
    if iqr == 0:
        return 0
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return int(((clean < low) | (clean > high)).sum())


def profile_dataframe(df: pd.DataFrame) -> DatasetProfile:
    """Build a full data-quality profile of ``df``."""
    n = len(df)
    column_profiles: list[ColumnProfile] = []

    for name in df.columns:
        series = df[name]
        missing = int(series.isna().sum())
        is_numeric = ptypes.is_numeric_dtype(series) and not ptypes.is_bool_dtype(series)

        stats: dict = {}
        top_values: dict = {}
        if is_numeric:
            clean = series.dropna()
            if not clean.empty:
                stats = {
                    "min": float(clean.min()),
                    "max": float(clean.max()),
                    "mean": float(clean.mean()),
                    "std": float(clean.std()) if len(clean) > 1 else 0.0,
                    "outliers": _iqr_outlier_count(series),
                }
        else:
            counts = series.dropna().astype(str).value_counts().head(5)
            top_values = {k: int(v) for k, v in counts.items()}

        column_profiles.append(ColumnProfile(
            name=str(name),
            dtype=str(series.dtype),
            count=int(series.notna().sum()),
            missing=missing,
            missing_pct=round(missing / n * 100, 2) if n else 0.0,
            unique=int(series.nunique(dropna=True)),
            is_numeric=is_numeric,
            stats=stats,
            top_values=top_values,
        ))

    return DatasetProfile(
        rows=n,
        columns=df.shape[1],
        duplicate_rows=int(df.duplicated().sum()),
        total_missing=int(df.isna().sum().sum()),
        column_profiles=column_profiles,
    )
