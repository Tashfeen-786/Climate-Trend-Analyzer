"""
Exploratory data analysis helpers: summary statistics, seasonal
patterns and correlation analysis.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

INDICATORS = ["temperature", "rainfall", "humidity", "co2", "sea_level", "wind_speed"]


def summary_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """Descriptive statistics for available numeric indicators."""
    cols = [c for c in INDICATORS if c in df.columns]
    stats = df[cols].describe().T
    stats["count"] = stats["count"].astype(int)
    return stats.round(2)


def monthly_pattern(df: pd.DataFrame, indicator: str) -> pd.DataFrame:
    """Average value of an indicator per calendar month (all years)."""
    return df.groupby("month")[indicator].mean().reset_index()


def yearly_comparison(df: pd.DataFrame, indicator: str) -> pd.DataFrame:
    """Yearly mean (total for rainfall) per region."""
    group = ["region", "year"] if "region" in df.columns else ["year"]
    if indicator == "rainfall":
        return df.groupby(group)[indicator].sum().reset_index()
    return df.groupby(group)[indicator].mean().reset_index()


def seasonal_heatmap_data(df: pd.DataFrame, indicator: str) -> pd.DataFrame:
    """Pivot table: rows = month, columns = year, values = indicator."""
    pivot = df.pivot_table(index="month", columns="year", values=indicator, aggfunc="mean")
    return pivot


def correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Pearson correlation matrix for available numeric indicators."""
    cols = [c for c in INDICATORS if c in df.columns]
    return df[cols].corr(numeric_only=True).round(3)


def key_findings(df: pd.DataFrame) -> list[str]:
    """Generate plain-language analytical findings from the data."""
    findings: list[str] = []
    if len(df) == 0:
        return findings

    start, end = df["date"].min().year, df["date"].max().year
    findings.append(
        f"Dataset covers {start}–{end} ({len(df)} monthly records, "
        f"{df['region'].nunique() if 'region' in df.columns else 1} region(s))."
    )

    if "temperature" in df.columns:
        yearly = df.groupby("year")["temperature"].mean()
        first5 = yearly.head(5).mean()
        last5 = yearly.tail(5).mean()
        diff = last5 - first5
        direction = "warming" if diff > 0 else "cooling"
        findings.append(
            f"Average temperature shows a {direction} trend: "
            f"{first5:.2f} °C (first 5 years) → {last5:.2f} °C (last 5 years), "
            f"a change of {diff:+.2f} °C."
        )
        hottest = df.loc[df["temperature"].idxmax()]
        coldest = df.loc[df["temperature"].idxmin()]
        findings.append(
            f"Hottest recorded month: {hottest['temperature']:.1f} °C "
            f"({hottest.get('region', '—')}, {pd.Timestamp(hottest['date']).strftime('%Y-%m')}). "
            f"Coldest: {coldest['temperature']:.1f} °C "
            f"({coldest.get('region', '—')}, {pd.Timestamp(coldest['date']).strftime('%Y-%m')})."
        )

    if "rainfall" in df.columns:
        yearly_rain = df.groupby("year")["rainfall"].sum()
        wettest = yearly_rain.idxmax()
        driest = yearly_rain.idxmin()
        findings.append(
            f"Wettest year: {wettest} ({yearly_rain.max():.0f} mm total across regions); "
            f"driest year: {driest} ({yearly_rain.min():.0f} mm)."
        )

    if "co2" in df.columns:
        co2_yearly = df.groupby("year")["co2"].mean()
        findings.append(
            f"CO₂ concentration rose from {co2_yearly.iloc[0]:.1f} ppm ({co2_yearly.index[0]}) "
            f"to {co2_yearly.iloc[-1]:.1f} ppm ({co2_yearly.index[-1]}), "
            f"an increase of {co2_yearly.iloc[-1] - co2_yearly.iloc[0]:.1f} ppm."
        )

    if "sea_level" in df.columns:
        sea_yearly = df.groupby("year")["sea_level"].mean()
        findings.append(
            f"Sea level rose by {sea_yearly.iloc[-1] - sea_yearly.iloc[0]:.1f} mm "
            f"over the study period (relative to the 1980 baseline)."
        )

    # Correlation highlights (correlation is not causation)
    if {"temperature", "co2"}.issubset(df.columns):
        corr = df["temperature"].corr(df["co2"])
        findings.append(
            f"Temperature and CO₂ are correlated (r = {corr:.2f}). "
            "This association alone does not prove causation."
        )
    if {"rainfall", "humidity"}.issubset(df.columns):
        corr = df["rainfall"].corr(df["humidity"])
        findings.append(
            f"Rainfall and humidity are correlated (r = {corr:.2f}), "
            "consistent with wetter months tending to be more humid."
        )
    return findings
