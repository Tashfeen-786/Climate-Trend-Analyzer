"""
Dataset loading and structural validation.

Supports CSV uploads / local files with flexible column naming.
Required columns: date, temperature (or a temperature alias).
Optional columns: year, month, region, country, rainfall, humidity,
co2, sea_level, wind_speed, data_source.
"""

from __future__ import annotations

import pandas as pd

# Canonical column -> accepted aliases (lowercase, stripped)
COLUMN_ALIASES = {
    "date": ["date", "datetime", "timestamp", "time"],
    "year": ["year", "yr"],
    "month": ["month", "mon"],
    "region": ["region", "location", "area", "city", "state"],
    "country": ["country", "nation"],
    "temperature": ["temperature", "temp", "avg_temperature", "mean_temperature",
                    "temperature_c", "temp_c", "tmean"],
    "rainfall": ["rainfall", "rain", "precipitation", "precip", "rainfall_mm"],
    "humidity": ["humidity", "relative_humidity", "rh", "humidity_pct"],
    "co2": ["co2", "co2_ppm", "carbon_dioxide", "co2_concentration"],
    "sea_level": ["sea_level", "sea_level_mm", "sealevel", "msl"],
    "wind_speed": ["wind_speed", "wind", "windspeed"],
    "data_source": ["data_source", "source", "origin"],
}

REQUIRED_COLUMNS = ["date", "temperature"]

# Physically plausible ranges used for invalid-value detection.
# Values outside these ranges are treated as data-entry errors, NOT as
# genuine environmental extremes.
VALID_RANGES = {
    "temperature": (-60.0, 60.0),   # deg C
    "rainfall": (0.0, 2000.0),     # mm per month
    "humidity": (0.0, 100.0),      # %
    "co2": (250.0, 600.0),         # ppm
    "sea_level": (-500.0, 1000.0), # mm relative to baseline
    "wind_speed": (0.0, 120.0),    # m/s
}


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Rename columns to canonical names where aliases match."""
    rename_map = {}
    lower_cols = {c.strip().lower(): c for c in df.columns}
    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            if alias in lower_cols:
                rename_map[lower_cols[alias]] = canonical
                break
    return df.rename(columns=rename_map)


def validate_dataset(df: pd.DataFrame) -> dict:
    """Validate dataset structure. Returns a report dict."""
    report = {
        "is_valid": False,
        "missing_required": [],
        "available_columns": list(df.columns),
        "available_indicators": [],
        "row_count": int(len(df)),
        "errors": [],
    }
    normalized = normalize_columns(df)
    report["available_columns"] = list(normalized.columns)

    for col in REQUIRED_COLUMNS:
        if col not in normalized.columns:
            report["missing_required"].append(col)
            report["errors"].append(f"Required column missing: {col}")

    indicators = ["temperature", "rainfall", "humidity", "co2", "sea_level", "wind_speed"]
    report["available_indicators"] = [c for c in indicators if c in normalized.columns]

    if not report["missing_required"] and len(normalized) > 0:
        report["is_valid"] = True
    elif len(normalized) == 0:
        report["errors"].append("Dataset is empty.")
    return report


def load_dataset(path: str | None = None, dataframe: pd.DataFrame | None = None) -> pd.DataFrame:
    """Load a climate dataset from a CSV path or an existing DataFrame."""
    if dataframe is not None:
        df = dataframe.copy()
    elif path is not None:
        df = pd.read_csv(path)
    else:
        raise ValueError("Provide either a file path or a DataFrame.")
    return normalize_columns(df)
