"""
Data validation and preprocessing pipeline.

Steps:
1. Date parsing + chronological sorting
2. Duplicate detection / removal
3. Invalid (physically impossible) value removal
4. Missing-value treatment (time-aware interpolation per region)
5. Monthly/yearly aggregation helpers
6. Data-quality report generation

Genuine environmental extremes are preserved; only physically impossible
values (e.g. humidity > 100%, temperature > 60 C) are removed.
"""

from __future__ import annotations

import pandas as pd

from src.data.loader import VALID_RANGES

NUMERIC_INDICATORS = ["temperature", "rainfall", "humidity", "co2", "sea_level", "wind_speed"]


def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Convert the date column to datetime and derive year/month."""
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    return df.sort_values(["region", "date"] if "region" in df.columns else ["date"]).reset_index(drop=True)


def detect_duplicates(df: pd.DataFrame) -> int:
    """Count exact duplicate rows."""
    return int(df.duplicated().sum())


def detect_invalid(df: pd.DataFrame) -> dict[str, int]:
    """Count physically impossible values per indicator."""
    counts = {}
    for col, (lo, hi) in VALID_RANGES.items():
        if col in df.columns:
            counts[col] = int(((df[col] < lo) | (df[col] > hi)).sum())
    return counts


def remove_invalid(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Remove rows with physically impossible values. Returns (df, removed)."""
    mask = pd.Series(False, index=df.index)
    for col, (lo, hi) in VALID_RANGES.items():
        if col in df.columns:
            mask |= (df[col] < lo) | (df[col] > hi)
    removed = int(mask.sum())
    return df.loc[~mask].reset_index(drop=True), removed


def handle_missing(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Fill missing values using per-region time interpolation.

    Falls back to median, then to 0 for rainfall. Returns (df, filled_counts).
    """
    df = df.copy()
    filled: dict[str, int] = {}
    group_col = "region" if "region" in df.columns else None

    for col in NUMERIC_INDICATORS:
        if col not in df.columns:
            continue
        n_missing = int(df[col].isna().sum())
        if n_missing == 0:
            filled[col] = 0
            continue
        if group_col:
            df[col] = df.groupby(group_col)[col].transform(
                lambda s: s.interpolate(method="linear", limit_direction="both")
            )
        else:
            df[col] = df[col].interpolate(method="linear", limit_direction="both")
        # Any remaining NaNs (e.g. all-NaN series) -> median / 0
        if df[col].isna().any():
            fill_val = df[col].median()
            if pd.isna(fill_val):
                fill_val = 0.0
            df[col] = df[col].fillna(fill_val)
        filled[col] = n_missing
    return df, filled


def clean_dataset(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Run the full cleaning pipeline. Returns (clean_df, quality_report)."""
    report: dict = {
        "total_records_raw": int(len(df)),
        "missing_values_raw": {},
        "duplicates_found": 0,
        "invalid_found": {},
        "invalid_removed": 0,
        "missing_filled": {},
        "cleaning_actions": [],
        "date_coverage": {},
        "available_indicators": [],
        "regions": [],
    }

    for col in NUMERIC_INDICATORS:
        if col in df.columns:
            report["missing_values_raw"][col] = int(df[col].isna().sum())
            report["available_indicators"].append(col)

    df = parse_dates(df)
    report["cleaning_actions"].append("Parsed dates and sorted chronologically.")

    report["duplicates_found"] = detect_duplicates(df)
    if report["duplicates_found"]:
        df = df.drop_duplicates().reset_index(drop=True)
        report["cleaning_actions"].append(f"Removed {report['duplicates_found']} duplicate rows.")

    report["invalid_found"] = detect_invalid(df)
    df, removed = remove_invalid(df)
    report["invalid_removed"] = removed
    if removed:
        report["cleaning_actions"].append(f"Removed {removed} physically impossible records.")

    df, filled = handle_missing(df)
    report["missing_filled"] = filled
    total_filled = sum(filled.values())
    if total_filled:
        report["cleaning_actions"].append(
            f"Filled {total_filled} missing values via per-region time interpolation."
        )

    report["total_records_clean"] = int(len(df))
    report["date_coverage"] = {
        "start": str(df["date"].min().date()),
        "end": str(df["date"].max().date()),
    }
    report["regions"] = sorted(df["region"].unique().tolist()) if "region" in df.columns else ["All"]
    return df, report


def monthly_aggregate(df: pd.DataFrame, indicator: str) -> pd.DataFrame:
    """Monthly mean per region (rainfall uses monthly total if already monthly)."""
    group = ["region", "year", "month"] if "region" in df.columns else ["year", "month"]
    agg = df.groupby(group)[indicator].mean().reset_index()
    agg["date"] = pd.to_datetime(agg[["year", "month"]].assign(day=1))
    return agg.sort_values("date")


def yearly_aggregate(df: pd.DataFrame, indicator: str) -> pd.DataFrame:
    """Yearly aggregation: mean for most indicators, total for rainfall."""
    group = ["region", "year"] if "region" in df.columns else ["year"]
    if indicator == "rainfall":
        agg = df.groupby(group)[indicator].sum().reset_index()
    else:
        agg = df.groupby(group)[indicator].mean().reset_index()
    return agg.sort_values("year")
