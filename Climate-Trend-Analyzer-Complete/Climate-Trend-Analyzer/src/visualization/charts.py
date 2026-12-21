"""
Visualization helpers (matplotlib + seaborn + plotly).

All functions return matplotlib figures (or plotly figures where noted)
so they can be shown in Streamlit and saved to images/graphs/.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

plt.rcParams.update(
    {
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.grid": True,
        "grid.alpha": 0.3,
        "font.size": 10,
    }
)

PALETTE = "viridis"


def _style(ax, title: str, xlabel: str, ylabel: str):
    ax.set_title(title, fontsize=13, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.legend(framealpha=0.9)


def temperature_trend(df: pd.DataFrame, region: str | None = None) -> plt.Figure:
    sub = df if region is None else df[df["region"] == region]
    fig, ax = plt.subplots(figsize=(12, 5))
    if "region" in sub.columns and region is None:
        for reg, g in sub.groupby("region"):
            ax.plot(g["date"], g["temperature"], label=reg, linewidth=1.2)
    else:
        ax.plot(sub["date"], sub["temperature"], color="#d62728", linewidth=1.2,
                label="Monthly temperature")
    _style(ax, "Temperature Trend Over Time", "Date", "Temperature (°C)")
    fig.tight_layout()
    return fig


def temperature_trend_with_moving_average(df: pd.DataFrame, window: int = 12) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(12, 5))
    for reg, g in df.groupby("region"):
        g = g.sort_values("date")
        ax.plot(g["date"], g["temperature"], alpha=0.35, linewidth=1, label=f"{reg} (monthly)")
        ax.plot(g["date"], g["temperature"].rolling(window, min_periods=1).mean(),
                linewidth=2, label=f"{reg} ({window}-mo avg)")
    _style(ax, f"Temperature Trend with {window}-Month Moving Average", "Date", "Temperature (°C)")
    fig.tight_layout()
    return fig


def monthly_pattern_chart(df: pd.DataFrame, indicator: str) -> plt.Figure:
    monthly = df.groupby("month")[indicator].mean()
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar(monthly.index, monthly.values, color="#1f77b4", edgecolor="white")
    ax.plot(monthly.index, monthly.values, color="#d62728", marker="o", linewidth=2)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
    _style(ax, f"Average {indicator.title()} by Month", "Month", indicator.title())
    fig.tight_layout()
    return fig


def yearly_comparison_chart(df: pd.DataFrame, indicator: str) -> plt.Figure:
    group = ["region", "year"] if "region" in df.columns else ["year"]
    yearly = df.groupby(group)[indicator].mean().reset_index()
    fig, ax = plt.subplots(figsize=(12, 5))
    for reg, g in yearly.groupby("region"):
        ax.plot(g["year"], g[indicator], marker="o", linewidth=2, label=reg)
    _style(ax, f"Yearly Average {indicator.title()} Comparison", "Year", indicator.title())
    fig.tight_layout()
    return fig


def rainfall_analysis_chart(df: pd.DataFrame) -> plt.Figure:
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    monthly = df.groupby("month")["rainfall"].mean()
    axes[0].bar(monthly.index, monthly.values, color="#1f77b4", edgecolor="white")
    axes[0].set_title("Average Monthly Rainfall", fontweight="bold")
    axes[0].set_xlabel("Month")
    axes[0].set_ylabel("Rainfall (mm)")
    axes[0].set_xticks(range(1, 13))

    yearly = df.groupby("year")["rainfall"].sum()
    axes[1].plot(yearly.index, yearly.values, marker="o", color="#2ca02c", linewidth=2)
    axes[1].fill_between(yearly.index, yearly.values, alpha=0.15, color="#2ca02c")
    axes[1].set_title("Total Annual Rainfall (all regions)", fontweight="bold")
    axes[1].set_xlabel("Year")
    axes[1].set_ylabel("Rainfall (mm)")
    fig.suptitle("Rainfall Analysis", fontsize=14, fontweight="bold")
    fig.tight_layout()
    return fig


def seasonal_heatmap(df: pd.DataFrame, indicator: str) -> plt.Figure:
    pivot = df.pivot_table(index="month", columns="year", values=indicator, aggfunc="mean")
    fig, ax = plt.subplots(figsize=(14, 5))
    sns.heatmap(pivot, cmap="coolwarm", ax=ax, cbar_kws={"label": indicator})
    ax.set_title(f"Seasonal Heatmap: {indicator.title()} (Month x Year)", fontweight="bold")
    ax.set_xlabel("Year")
    ax.set_ylabel("Month")
    fig.tight_layout()
    return fig


def correlation_heatmap(df: pd.DataFrame) -> plt.Figure:
    cols = [c for c in ["temperature", "rainfall", "humidity", "co2", "sea_level", "wind_speed"]
            if c in df.columns]
    corr = df[cols].corr()
    fig, ax = plt.subplots(figsize=(8, 6.5))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=ax,
                linewidths=0.5)
    ax.set_title("Climate Indicator Correlation Heatmap", fontweight="bold")
    fig.tight_layout()
    return fig


def scatter_relationship(df: pd.DataFrame, x: str, y: str) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.scatter(df[x], df[y], alpha=0.4, s=18, color="#9467bd")
    # Regression line
    coef = np.polyfit(df[x], df[y], 1)
    xs = np.linspace(df[x].min(), df[x].max(), 100)
    ax.plot(xs, np.polyval(coef, xs), color="#d62728", linewidth=2, label="Linear fit")
    _style(ax, f"{y.title()} vs {x.title()}", x.title(), y.title())
    fig.tight_layout()
    return fig


def anomaly_chart(df: pd.DataFrame, anomalies: pd.DataFrame, indicator: str) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(13, 5.5))
    if "region" in df.columns:
        for reg, g in df.groupby("region"):
            ax.plot(g["date"], g[indicator], linewidth=1, alpha=0.7, label=reg)
    else:
        ax.plot(df["date"], df[indicator], color="#1f77b4", linewidth=1, label="Observed")
    if not anomalies.empty:
        ax.scatter(anomalies["date"], anomalies["observed_value"], color="#d62728",
                   s=70, zorder=5, label="Anomalies", edgecolors="white")
    _style(ax, f"Anomaly Detection: {indicator.title()}", "Date", indicator.title())
    fig.tight_layout()
    return fig


def forecast_chart(result: dict) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(13, 5.5))
    ax.plot(result["history_dates"], result["history_values"], color="#1f77b4",
            linewidth=1.2, label="Historical (observed)")
    ax.plot(result["test_dates"], result["test_actual"], color="#2ca02c",
            linewidth=2, marker="o", markersize=3, label="Test actual")
    ax.plot(result["test_dates"], result["test_predictions"], color="#ff7f0e",
            linewidth=2, linestyle="--", label="Test predicted")
    ax.plot(result["future_dates"], result["future_predictions"], color="#d62728",
            linewidth=2, linestyle="--", marker="s", markersize=4, label="Future forecast")
    ax.fill_between(result["future_dates"], result["lower"], result["upper"],
                    color="#d62728", alpha=0.15, label="95% interval")
    _style(ax, f"Forecast: {result['indicator'].title()} ({result['method']})", "Date",
           result["indicator"].title())
    fig.tight_layout()
    return fig


def regional_comparison_chart(df: pd.DataFrame, indicator: str) -> plt.Figure:
    yearly = df.groupby(["region", "year"])[indicator].mean().reset_index()
    fig, ax = plt.subplots(figsize=(12, 5))
    for reg, g in yearly.groupby("region"):
        ax.plot(g["year"], g[indicator], marker="o", linewidth=2, label=reg)
    _style(ax, f"Regional Comparison: {indicator.title()}", "Year", indicator.title())
    fig.tight_layout()
    return fig


def distribution_chart(df: pd.DataFrame, indicator: str) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(10, 4.5))
    sns.histplot(df[indicator], bins=40, color="#1f77b4", edgecolor="white", ax=ax)
    ax.axvline(df[indicator].mean(), color="#d62728", linewidth=2, label="Mean")
    ax.axvline(df[indicator].median(), color="#2ca02c", linewidth=2, linestyle="--",
               label="Median")
    _style(ax, f"Distribution of {indicator.title()}", indicator.title(), "Count")
    fig.tight_layout()
    return fig


def interactive_trend(df: pd.DataFrame, indicator: str):
    """Plotly interactive time-series chart."""
    import plotly.express as px

    color = "region" if "region" in df.columns else None
    fig = px.line(df, x="date", y=indicator, color=color,
                  title=f"Interactive {indicator.title()} Trend",
                  labels={indicator: indicator.title(), "date": "Date"})
    fig.update_layout(template="plotly_white")
    return fig
