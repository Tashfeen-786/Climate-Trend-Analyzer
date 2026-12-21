"""
Climate anomaly detection.

Methods:
- Z-score (global, per indicator)
- IQR (interquartile range fences)
- Rolling deviation (vs. 12-month rolling mean)
- Isolation Forest (scikit-learn, multivariate)

Severity classification:
- High: |z| >= 3 or beyond 3*IQR fence
- Moderate: |z| >= 2 or beyond 1.5*IQR fence
- Mild: flagged by the selected method but below moderate thresholds

Note: a statistical anomaly is not automatically a verified extreme-weather
event; it only means the observation is unusual relative to the dataset.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

INDICATORS = ["temperature", "rainfall", "humidity", "co2", "sea_level", "wind_speed"]


def _severity(z: float) -> str:
    az = abs(z)
    if az >= 3:
        return "High"
    if az >= 2:
        return "Moderate"
    return "Mild"


def detect_zscore(df: pd.DataFrame, indicator: str, threshold: float = 2.0) -> pd.DataFrame:
    """Flag observations with |z-score| >= threshold.

    The Z-score is seasonal-aware: each observation is compared with the
    monthly climatology (average for that calendar month) of its own region,
    so normal seasonal variation is not flagged as anomalous. The z-score
    uses the standard deviation of the deseasonalized deviations.
    """
    sub = df.copy()
    if "month" not in sub.columns:
        sub["month"] = sub["date"].dt.month
    if "region" in sub.columns:
        climatology = sub.groupby(["region", "month"])[indicator].transform("mean")
        deviation = sub[indicator] - climatology
        stds = deviation.groupby(sub["region"]).transform("std")
    else:
        climatology = sub.groupby("month")[indicator].transform("mean")
        deviation = sub[indicator] - climatology
        stds = deviation.std()
    if (stds == 0).all() or pd.isna(stds).all():
        return pd.DataFrame()
    sub["z_score"] = deviation / stds
    flagged = sub[sub["z_score"].abs() >= threshold].copy()
    flagged["method"] = "Z-score (seasonal-aware)"
    flagged["expected_value"] = climatology.loc[flagged.index]
    flagged["deviation"] = flagged[indicator] - flagged["expected_value"]
    flagged["severity"] = flagged["z_score"].apply(_severity)
    return flagged


def detect_iqr(df: pd.DataFrame, indicator: str, k: float = 1.5) -> pd.DataFrame:
    """Flag observations outside the IQR fences (per region when available)."""
    sub = df.copy()
    if "region" in sub.columns:
        q1 = sub.groupby("region")[indicator].transform(lambda s: s.quantile(0.25))
        q3 = sub.groupby("region")[indicator].transform(lambda s: s.quantile(0.75))
        median = sub.groupby("region")[indicator].transform("median")
        std = sub.groupby("region")[indicator].transform("std")
    else:
        q1, q3 = sub[indicator].quantile(0.25), sub[indicator].quantile(0.75)
        median = sub[indicator].median()
        std = sub[indicator].std()
    iqr = q3 - q1
    lower, upper = q1 - k * iqr, q3 + k * iqr
    flagged = sub[(sub[indicator] < lower) | (sub[indicator] > upper)].copy()
    if flagged.empty:
        return flagged
    std_flagged = std.loc[flagged.index] if hasattr(std, "loc") else std
    std_flagged = std_flagged.replace(0, 1) if hasattr(std_flagged, "replace") else (std_flagged or 1)
    flagged["z_score"] = (flagged[indicator] - median.loc[flagged.index]) / std_flagged
    flagged["method"] = "IQR"
    flagged["expected_value"] = median.loc[flagged.index]
    flagged["deviation"] = flagged[indicator] - flagged["expected_value"]
    flagged["severity"] = flagged["z_score"].apply(_severity)
    return flagged


def detect_rolling(df: pd.DataFrame, indicator: str, window: int = 12,
                   threshold: float = 2.0) -> pd.DataFrame:
    """Flag observations deviating strongly from their rolling mean."""
    sub = df.sort_values(["region", "date"] if "region" in df.columns else ["date"]).copy()
    if "region" in sub.columns:
        sub["rolling_mean"] = sub.groupby("region")[indicator].transform(
            lambda s: s.rolling(window=window, min_periods=1).mean()
        )
        sub["rolling_std"] = sub.groupby("region")[indicator].transform(
            lambda s: s.rolling(window=window, min_periods=2).std()
        )
    else:
        sub["rolling_mean"] = sub[indicator].rolling(window=window, min_periods=1).mean()
        sub["rolling_std"] = sub[indicator].rolling(window=window, min_periods=2).std()
    sub["rolling_std"] = sub["rolling_std"].replace(0, np.nan)
    sub["z_score"] = (sub[indicator] - sub["rolling_mean"]) / sub["rolling_std"]
    flagged = sub[sub["z_score"].abs() >= threshold].copy()
    if flagged.empty:
        return flagged
    flagged["method"] = "Rolling deviation"
    flagged["expected_value"] = flagged["rolling_mean"]
    flagged["deviation"] = flagged[indicator] - flagged["rolling_mean"]
    flagged["severity"] = flagged["z_score"].apply(_severity)
    return flagged


def detect_isolation_forest(df: pd.DataFrame, indicators: list[str] | None = None,
                            contamination: float = 0.02) -> pd.DataFrame:
    """Multivariate anomaly detection with Isolation Forest."""
    cols = [c for c in (indicators or INDICATORS) if c in df.columns]
    if len(cols) < 2:
        return pd.DataFrame()
    sub = df.copy()
    model = IsolationForest(contamination=contamination, random_state=42)
    sub["if_score"] = model.fit_predict(sub[cols].fillna(sub[cols].median()))
    flagged = sub[sub["if_score"] == -1].copy()
    if flagged.empty:
        return flagged
    flagged["method"] = "Isolation Forest"
    flagged["z_score"] = np.nan
    flagged["expected_value"] = np.nan
    flagged["deviation"] = np.nan
    flagged["severity"] = "Moderate"
    flagged["indicator"] = ", ".join(cols)
    return flagged


def detect_anomalies(df: pd.DataFrame, indicator: str, method: str = "zscore",
                     threshold: float = 2.0) -> pd.DataFrame:
    """Dispatch to the selected detection method. Returns a tidy table."""
    if method == "zscore":
        flagged = detect_zscore(df, indicator, threshold)
    elif method == "iqr":
        flagged = detect_iqr(df, indicator)
    elif method == "rolling":
        flagged = detect_rolling(df, indicator, threshold=threshold)
    elif method == "isolation_forest":
        flagged = detect_isolation_forest(df, [indicator])
        if flagged.empty:
            return flagged
        flagged["indicator"] = indicator
    else:
        raise ValueError(f"Unknown method: {method}")

    if flagged.empty:
        return flagged

    out = pd.DataFrame(
        {
            "date": flagged["date"],
            "region": flagged["region"] if "region" in flagged.columns else "All",
            "indicator": indicator,
            "observed_value": flagged[indicator],
            "expected_value": flagged["expected_value"],
            "deviation": flagged["deviation"],
            "z_score": flagged["z_score"],
            "severity": flagged["severity"],
            "method": flagged["method"],
        }
    )
    return out.sort_values("date").reset_index(drop=True)
