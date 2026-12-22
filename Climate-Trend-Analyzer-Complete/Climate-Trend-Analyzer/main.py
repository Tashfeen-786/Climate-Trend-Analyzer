"""
Climate Trend Analyzer — end-to-end CLI pipeline.

Usage:
    python main.py                # generate data, clean, analyse, forecast, report
    python main.py --skip-forecast

Outputs:
    data/raw/climate_data.csv          raw (synthetic) dataset
    data/processed/cleaned_data.csv    cleaned dataset
    outputs/analysis/anomalies.csv     detected anomalies
    outputs/forecasts/forecast.csv     forecast table
    outputs/reports/analysis_report.md analytical report
    images/graphs/*.png                analytical charts
"""

from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.data.dataset_generator import save_synthetic_dataset
from src.data.loader import load_dataset
from src.preprocessing.cleaner import clean_dataset
from src.trends.trend_analysis import trend_summary
from src.anomalies.detector import detect_anomalies
from src.forecasting.forecaster import run_forecast, save_model
from src.reporting.report_generator import (
    generate_analysis_report,
    export_anomalies_csv,
    export_forecast_csv,
)
from src.visualization import charts

BASE = os.path.dirname(os.path.abspath(__file__))


def main() -> None:
    parser = argparse.ArgumentParser(description="Climate Trend Analyzer pipeline")
    parser.add_argument("--skip-forecast", action="store_true")
    parser.add_argument("--horizon", type=int, default=24)
    args = parser.parse_args()

    raw_path = os.path.join(BASE, "data", "raw", "climate_data.csv")
    clean_path = os.path.join(BASE, "data", "processed", "cleaned_data.csv")
    graphs_dir = os.path.join(BASE, "images", "graphs")

    print("Step 1/7: Generating synthetic climate dataset ...")
    save_synthetic_dataset(raw_path)

    print("Step 2/7: Loading and cleaning data ...")
    df = load_dataset(path=raw_path)
    clean, quality = clean_dataset(df)
    clean.to_csv(clean_path, index=False)
    print(f"  Raw: {quality['total_records_raw']} -> Clean: {quality['total_records_clean']}")

    print("Step 3/7: Trend analysis ...")
    trends = [trend_summary(clean, ind) for ind in ["temperature", "rainfall", "co2", "sea_level"]
              if ind in clean.columns]
    for t in trends:
        print(f"  {t['indicator']}: slope/year={t['slope_per_year']:.4f}, "
              f"MK direction={t['mann_kendall']['direction']}, p={t['mann_kendall']['p_value']:.4f}")

    print("Step 4/7: Anomaly detection ...")
    anomalies = detect_anomalies(clean, "temperature", method="zscore", threshold=2.0)
    export_anomalies_csv(anomalies, os.path.join(BASE, "outputs", "analysis", "anomalies.csv"))
    print(f"  Detected {len(anomalies)} temperature anomalies")

    forecast_result = None
    if not args.skip_forecast:
        print("Step 5/7: Forecasting temperature (24 months) ...")
        forecast_region = sorted(clean["region"].unique())[0] if "region" in clean.columns else None
        forecast_result = run_forecast(clean, "temperature", region=forecast_region,
                                       method="Linear Regression", horizon=args.horizon)
        export_forecast_csv(forecast_result,
                            os.path.join(BASE, "outputs", "forecasts", "forecast.csv"))
        if forecast_result["model"] is not None:
            save_model(forecast_result["model"],
                       os.path.join(BASE, "models", "temperature_linear_regression.joblib"))
        m = forecast_result["metrics"]
        print(f"  MAE={m['mae']:.3f}, RMSE={m['rmse']:.3f}")
    else:
        print("Step 5/7: Forecasting skipped.")

    print("Step 6/7: Generating charts ...")
    charts.temperature_trend_with_moving_average(clean).savefig(
        os.path.join(graphs_dir, "01_temperature_trend.png"), dpi=150)
    charts.rainfall_analysis_chart(clean).savefig(
        os.path.join(graphs_dir, "02_rainfall_analysis.png"), dpi=150)
    charts.seasonal_heatmap(clean, "temperature").savefig(
        os.path.join(graphs_dir, "03_climate_heatmap.png"), dpi=150)
    charts.correlation_heatmap(clean).savefig(
        os.path.join(graphs_dir, "04_correlation_analysis.png"), dpi=150)
    charts.anomaly_chart(clean, anomalies, "temperature").savefig(
        os.path.join(graphs_dir, "05_anomaly_detection.png"), dpi=150)
    if forecast_result is not None:
        charts.forecast_chart(forecast_result).savefig(
            os.path.join(graphs_dir, "06_actual_vs_predicted.png"), dpi=150)
    charts.regional_comparison_chart(clean, "temperature").savefig(
        os.path.join(graphs_dir, "07_regional_comparison.png"), dpi=150)

    print("Step 7/7: Writing analytical report ...")
    report = generate_analysis_report(clean, quality, trends, anomalies, forecast_result)
    report_path = os.path.join(BASE, "outputs", "reports", "analysis_report.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)

    print("\nPipeline complete. Key outputs:")
    print(f"  - {clean_path}")
    print(f"  - {report_path}")
    print(f"  - {graphs_dir}/")
    print("\nRun the dashboard with:  streamlit run app/app.py")


if __name__ == "__main__":
    main()
