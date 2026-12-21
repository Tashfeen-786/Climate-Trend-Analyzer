"""
Climate trend analysis: moving averages, linear trend estimation and
Mann-Kendall significance testing.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats  # noqa: F401  (kept for parity with common stacks)


def add_moving_average(df: pd.DataFrame, column: str, window: int = 12) -> pd.DataFrame:
    """Add a rolling-mean column (per region when available)."""
    df = df.copy()
    if "region" in df.columns:
        df[f"{column}_rolling_{window}"] = df.groupby("region")[column].transform(
            lambda s: s.rolling(window=window, min_periods=1).mean()
        )
    else:
        df[f"{column}_rolling_{window}"] = df[column].rolling(window=window, min_periods=1).mean()
    return df


def linear_trend(series: pd.Series) -> dict:
    """Fit a least-squares linear trend. Returns slope, intercept, R^2."""
    x = np.arange(len(series), dtype=float)
    y = series.to_numpy(dtype=float)
    slope, intercept = np.polyfit(x, y, 1)
    y_pred = slope * x + intercept
    ss_res = float(np.sum((y - y_pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
    return {"slope": float(slope), "intercept": float(intercept), "r_squared": float(r2)}


def mann_kendall(series: pd.Series) -> dict:
    """Mann-Kendall trend test (non-parametric).

    Returns S statistic, Kendall's tau, z-score and two-sided p-value.
    """
    x = series.to_numpy(dtype=float)
    n = len(x)
    s_stat = 0
    for i in range(n - 1):
        for j in range(i + 1, n):
            s_stat += np.sign(x[j] - x[i])
    # Tie correction
    _, counts = np.unique(x, return_counts=True)
    tie_term = np.sum(counts * (counts - 1) * (2 * counts + 5))
    var_s = (n * (n - 1) * (2 * n + 5) - tie_term) / 18.0
    if s_stat > 0:
        z = (s_stat - 1) / np.sqrt(var_s) if var_s > 0 else 0.0
    elif s_stat < 0:
        z = (s_stat + 1) / np.sqrt(var_s) if var_s > 0 else 0.0
    else:
        z = 0.0
    # Two-sided p-value from normal approximation
    from math import erf, sqrt

    p_value = 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2))))
    tau = s_stat / (0.5 * n * (n - 1)) if n > 1 else 0.0
    return {
        "s_statistic": int(s_stat),
        "tau": float(tau),
        "z_score": float(z),
        "p_value": float(p_value),
        "significant_05": bool(p_value < 0.05),
        "direction": "increasing" if tau > 0 else ("decreasing" if tau < 0 else "no trend"),
    }


def _single_series_summary(series: pd.Series) -> dict:
    lt = linear_trend(series)
    mk = mann_kendall(series)
    return {
        "slope_per_month": lt["slope"],
        "slope_per_year": float(lt["slope"] * 12),  # monthly data
        "r_squared": lt["r_squared"],
        "mann_kendall": mk,
        "mean": float(series.mean()),
        "min": float(series.min()),
        "max": float(series.max()),
    }


def trend_summary(df: pd.DataFrame, indicator: str, region: str | None = None) -> dict:
    """Full trend summary for one indicator.

    When multiple regions are present and no region is specified, trends are
    computed per region and averaged (pooling regions with different base
    climates into one series would produce a meaningless trend).
    """
    if region is not None:
        sub = df[df["region"] == region].sort_values("date")
        series = sub[indicator].reset_index(drop=True)
        s = _single_series_summary(series)
        return {
            "indicator": indicator,
            "region": region,
            "n_observations": int(len(series)),
            "period": f"{sub['date'].min().date()} to {sub['date'].max().date()}",
            **s,
        }

    if "region" in df.columns and df["region"].nunique() > 1:
        per_region = []
        for reg, g in df.groupby("region"):
            s = _single_series_summary(g.sort_values("date")[indicator].reset_index(drop=True))
            s["region"] = reg
            per_region.append(s)
        slopes = [p["slope_per_year"] for p in per_region]
        taus = [p["mann_kendall"]["tau"] for p in per_region]
        pvals = [p["mann_kendall"]["p_value"] for p in per_region]
        directions = [p["mann_kendall"]["direction"] for p in per_region]
        majority = max(set(directions), key=directions.count)
        return {
            "indicator": indicator,
            "region": "All regions (per-region average)",
            "n_observations": int(len(df)),
            "period": f"{df['date'].min().date()} to {df['date'].max().date()}",
            "slope_per_month": float(np.mean([p["slope_per_month"] for p in per_region])),
            "slope_per_year": float(np.mean(slopes)),
            "r_squared": float(np.mean([p["r_squared"] for p in per_region])),
            "mann_kendall": {
                "s_statistic": 0,
                "tau": float(np.mean(taus)),
                "z_score": 0.0,
                "p_value": float(np.mean(pvals)),
                "significant_05": bool(np.mean(pvals) < 0.05),
                "direction": majority,
            },
            "mean": float(np.mean([p["mean"] for p in per_region])),
            "min": float(np.min([p["min"] for p in per_region])),
            "max": float(np.max([p["max"] for p in per_region])),
            "per_region": per_region,
        }

    sub = df.sort_values("date")
    series = sub[indicator].reset_index(drop=True)
    s = _single_series_summary(series)
    return {
        "indicator": indicator,
        "region": "All regions",
        "n_observations": int(len(series)),
        "period": f"{sub['date'].min().date()} to {sub['date'].max().date()}",
        **s,
    }


def year_over_year(df: pd.DataFrame, indicator: str) -> pd.DataFrame:
    """Yearly means with year-over-year change."""
    group = ["region", "year"] if "region" in df.columns else ["year"]
    yearly = df.groupby(group)[indicator].mean().reset_index()
    yearly["yoy_change"] = yearly.groupby("region")[indicator].diff() if "region" in df.columns else yearly[indicator].diff()
    return yearly
