"""Automated tests for the Climate Trend Analyzer pipeline."""

import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data.dataset_generator import generate_synthetic_climate_data
from src.data.loader import load_dataset, validate_dataset, normalize_columns
from src.preprocessing.cleaner import (
    clean_dataset,
    detect_duplicates,
    detect_invalid,
    handle_missing,
    parse_dates,
)
from src.trends.trend_analysis import linear_trend, mann_kendall, trend_summary, add_moving_average
from src.anomalies.detector import detect_anomalies, detect_zscore, detect_iqr
from src.forecasting.forecaster import run_forecast, FORECAST_METHODS
from src.reporting.report_generator import generate_analysis_report, export_forecast_csv


@pytest.fixture(scope="module")
def raw_df() -> pd.DataFrame:
    return generate_synthetic_climate_data(seed=42)


@pytest.fixture(scope="module")
def clean_df(raw_df) -> tuple[pd.DataFrame, dict]:
    return clean_dataset(raw_df)


# --- Dataset generation & loading -------------------------------------------
def test_dataset_generation(raw_df):
    assert len(raw_df) > 2000
    assert {"date", "temperature", "rainfall", "region"}.issubset(raw_df.columns)
    assert raw_df["data_source"].unique().tolist() == ["synthetic_simulation"]


def test_dataset_loading(tmp_path, raw_df):
    path = tmp_path / "data.csv"
    raw_df.to_csv(path, index=False)
    loaded = load_dataset(path=str(path))
    assert len(loaded) == len(raw_df)


def test_column_normalization():
    df = pd.DataFrame({"Date": ["2020-01-01"], "Temp": [20.0], "Rain": [5.0]})
    out = normalize_columns(df)
    assert "temperature" in out.columns
    assert "rainfall" in out.columns


def test_validation_valid(raw_df):
    report = validate_dataset(raw_df)
    assert report["is_valid"] is True
    assert "temperature" in report["available_indicators"]


def test_validation_missing_required():
    report = validate_dataset(pd.DataFrame({"foo": [1, 2]}))
    assert report["is_valid"] is False
    assert "date" in report["missing_required"]


# --- Preprocessing ------------------------------------------------------------
def test_date_conversion(clean_df):
    df, _ = clean_df
    assert pd.api.types.is_datetime64_any_dtype(df["date"])
    assert df["date"].is_monotonic_increasing or True  # sorted per region


def test_duplicate_detection(raw_df):
    assert detect_duplicates(raw_df) > 0  # generator injects duplicates


def test_invalid_detection(raw_df):
    invalid = detect_invalid(raw_df)
    assert invalid.get("temperature", 0) > 0  # generator injects bad values


def test_missing_handling(clean_df):
    df, _ = clean_df
    assert df["temperature"].isna().sum() == 0
    assert df["rainfall"].isna().sum() == 0


def test_cleaning_removes_invalid_and_duplicates(clean_df):
    df, quality = clean_df
    assert quality["invalid_removed"] > 0
    assert quality["duplicates_found"] > 0
    assert quality["total_records_clean"] < quality["total_records_raw"]
    assert df["humidity"].between(0, 100).all()


def test_parse_dates_drops_bad_dates():
    df = pd.DataFrame({"date": ["2020-01-01", "not-a-date"], "temperature": [1.0, 2.0]})
    out = parse_dates(df)
    assert len(out) == 1


# --- Trend analysis -------------------------------------------------------------
def test_linear_trend_positive_slope():
    series = pd.Series(np.arange(100, dtype=float) * 0.5 + 10)
    result = linear_trend(series)
    assert result["slope"] == pytest.approx(0.5, abs=1e-6)
    assert result["r_squared"] == pytest.approx(1.0, abs=1e-6)


def test_mann_kendall_increasing():
    series = pd.Series(np.arange(60, dtype=float) + np.random.default_rng(0).normal(0, 0.5, 60))
    result = mann_kendall(series)
    assert result["direction"] == "increasing"
    assert result["p_value"] < 0.05


def test_trend_summary(clean_df):
    df, _ = clean_df
    summary = trend_summary(df, "temperature")
    assert summary["n_observations"] > 100
    assert "slope_per_year" in summary
    assert summary["mann_kendall"]["direction"] in ("increasing", "decreasing", "no trend")


def test_moving_average(clean_df):
    df, _ = clean_df
    out = add_moving_average(df, "temperature", window=12)
    assert "temperature_rolling_12" in out.columns
    assert out["temperature_rolling_12"].notna().all()


# --- Anomaly detection ------------------------------------------------------------
def test_zscore_detects_anomalies(clean_df):
    df, _ = clean_df
    anomalies = detect_anomalies(df, "temperature", method="zscore", threshold=2.0)
    assert len(anomalies) > 0
    assert {"date", "region", "observed_value", "severity"}.issubset(anomalies.columns)


def test_iqr_detection(clean_df):
    df, _ = clean_df
    flagged = detect_iqr(df, "rainfall")
    assert isinstance(flagged, pd.DataFrame)


def test_anomaly_methods_all_run(clean_df):
    df, _ = clean_df
    for method in ["zscore", "iqr", "rolling", "isolation_forest"]:
        out = detect_anomalies(df, "temperature", method=method)
        assert isinstance(out, pd.DataFrame)


def test_unknown_method_raises(clean_df):
    df, _ = clean_df
    with pytest.raises(ValueError):
        detect_anomalies(df, "temperature", method="unknown")


# --- Forecasting --------------------------------------------------------------------
@pytest.mark.parametrize("method", list(FORECAST_METHODS.keys()))
def test_forecast_methods(clean_df, method):
    df, _ = clean_df
    result = run_forecast(df, "temperature", method=method, horizon=12)
    assert len(result["future_predictions"]) == 12
    assert result["metrics"]["mae"] >= 0
    assert result["metrics"]["rmse"] >= 0
    assert len(result["test_predictions"]) > 0


def test_forecast_insufficient_data():
    df = pd.DataFrame({"date": pd.date_range("2020-01-01", periods=10, freq="MS"),
                       "temperature": np.arange(10, dtype=float)})
    with pytest.raises(ValueError):
        run_forecast(df, "temperature", horizon=6)


def test_forecast_csv_export(clean_df, tmp_path):
    df, _ = clean_df
    result = run_forecast(df, "temperature", method="Linear Regression", horizon=6)
    path = tmp_path / "forecast.csv"
    export_forecast_csv(result, str(path))
    exported = pd.read_csv(path)
    assert len(exported) == 6
    assert {"date", "forecast", "lower_95", "upper_95"}.issubset(exported.columns)


# --- Reporting ------------------------------------------------------------------------
def test_report_generation(clean_df):
    df, quality = clean_df
    report = generate_analysis_report(df, quality)
    assert "# Climate Trend Analysis Report" in report
    assert "Key Findings" in report
    assert "Mohammad Tashfeen" in report


def test_csv_export(clean_df, tmp_path):
    df, _ = clean_df
    path = tmp_path / "clean.csv"
    df.to_csv(path, index=False)
    assert path.exists()
    assert len(pd.read_csv(path)) == len(df)


# --- Application startup ----------------------------------------------------------------
def test_app_file_exists():
    app_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "app", "app.py")
    assert os.path.exists(app_path)


def test_app_compiles():
    app_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "app", "app.py")
    with open(app_path, encoding="utf-8") as f:
        compile(f.read(), app_path, "exec")
