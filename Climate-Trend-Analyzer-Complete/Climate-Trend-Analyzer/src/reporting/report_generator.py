"""
Report generation: analytical summary (Markdown), anomaly tables,
forecast tables and CSV exports.
"""

from __future__ import annotations

from datetime import datetime

import pandas as pd

from src.analytics.eda import key_findings, summary_statistics


def generate_analysis_report(df: pd.DataFrame, quality_report: dict,
                             trend_summaries: list[dict] | None = None,
                             anomalies: pd.DataFrame | None = None,
                             forecast_result: dict | None = None) -> str:
    """Build a Markdown analytical report from actual computed results."""
    lines: list[str] = []
    lines.append("# Climate Trend Analysis Report")
    lines.append("")
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("")
    lines.append("## Dataset Overview")
    lines.append("")
    lines.append(f"- Raw records: {quality_report.get('total_records_raw', len(df))}")
    lines.append(f"- Clean records: {quality_report.get('total_records_clean', len(df))}")
    cov = quality_report.get("date_coverage", {})
    lines.append(f"- Date coverage: {cov.get('start', '—')} to {cov.get('end', '—')}")
    lines.append(f"- Regions: {', '.join(quality_report.get('regions', []))}")
    lines.append(f"- Indicators: {', '.join(quality_report.get('available_indicators', []))}")
    lines.append("")
    lines.append("## Data Quality")
    lines.append("")
    lines.append(f"- Duplicates removed: {quality_report.get('duplicates_found', 0)}")
    lines.append(f"- Invalid records removed: {quality_report.get('invalid_removed', 0)}")
    lines.append(f"- Missing values filled: {sum(quality_report.get('missing_filled', {}).values())}")
    for action in quality_report.get("cleaning_actions", []):
        lines.append(f"- {action}")
    lines.append("")
    lines.append("## Summary Statistics")
    lines.append("")
    lines.append(summary_statistics(df).to_markdown())
    lines.append("")
    lines.append("## Key Findings")
    lines.append("")
    for finding in key_findings(df):
        lines.append(f"- {finding}")
    lines.append("")

    if trend_summaries:
        lines.append("## Trend Analysis (Mann-Kendall + Linear Trend)")
        lines.append("")
        lines.append("| Indicator | Region | Slope/year | R² | MK tau | p-value | Direction |")
        lines.append("|---|---|---|---|---|---|---|")
        for t in trend_summaries:
            mk = t["mann_kendall"]
            lines.append(
                f"| {t['indicator']} | {t['region']} | {t['slope_per_year']:.4f} | "
                f"{t['r_squared']:.3f} | {mk['tau']:.3f} | {mk['p_value']:.4f} | {mk['direction']} |"
            )
        lines.append("")

    if anomalies is not None and not anomalies.empty:
        lines.append("## Detected Anomalies")
        lines.append("")
        lines.append(f"Total anomalies detected: {len(anomalies)}")
        lines.append("")
        lines.append(anomalies.head(50).to_markdown(index=False))
        lines.append("")
    elif anomalies is not None:
        lines.append("## Detected Anomalies")
        lines.append("")
        lines.append("No anomalies detected with the selected settings.")
        lines.append("")

    if forecast_result is not None:
        m = forecast_result["metrics"]
        lines.append("## Forecast Summary")
        lines.append("")
        lines.append(f"- Indicator: {forecast_result['indicator']}")
        lines.append(f"- Region: {forecast_result['region']}")
        lines.append(f"- Method: {forecast_result['method']}")
        lines.append(f"- MAE (test): {m['mae']:.3f}")
        lines.append(f"- RMSE (test): {m['rmse']:.3f}")
        lines.append(f"- Test observations: {m['n_test']}")
        lines.append("")
        lines.append("Forecasted values are statistical extrapolations, not physical "
                     "climate projections, and carry no guaranteed accuracy.")
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("**Note:** Correlation does not imply causation. Synthetic demonstration "
                 "records are labelled `synthetic_simulation` and are not real observations.")
    lines.append("")
    lines.append("Developed by Mohammad Tashfeen")
    return "\n".join(lines)


def export_anomalies_csv(anomalies: pd.DataFrame, path: str) -> None:
    anomalies.to_csv(path, index=False)


def export_forecast_csv(forecast_result: dict, path: str) -> None:
    df = pd.DataFrame(
        {
            "date": forecast_result["future_dates"],
            "indicator": forecast_result["indicator"],
            "forecast": forecast_result["future_predictions"],
            "lower_95": forecast_result["lower"],
            "upper_95": forecast_result["upper"],
            "method": forecast_result["method"],
        }
    )
    df.to_csv(path, index=False)
