"""
Climate forecasting module.

Methods:
- Linear Regression (trend extrapolation on time index)
- ARIMA (statsmodels, auto-selected order from data length)
- Seasonal-naive baseline (repeat the last 12 months)

Evaluation uses a chronological train/test split (no future leakage)
with MAE and RMSE. Forecast intervals are provided for ARIMA where
supported; linear regression intervals use residual standard deviation.
"""

from __future__ import annotations

import warnings

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

warnings.filterwarnings("ignore")


def _rmse(y_true, y_pred) -> float:
    return float(np.sqrt(mean_squared_error(y_true, y_pred)))


def _evaluate(y_true, y_pred) -> dict:
    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "rmse": _rmse(y_true, y_pred),
        "n_test": int(len(y_true)),
    }


def _split(series: pd.Series, test_fraction: float = 0.2):
    n = len(series)
    n_test = max(12, int(n * test_fraction))
    n_test = min(n_test, n - 12)  # keep at least 12 training points
    return series.iloc[:-n_test], series.iloc[-n_test:]


def forecast_linear_regression(series: pd.Series, horizon: int = 24,
                               test_fraction: float = 0.2) -> dict:
    """Linear-regression trend forecast with chronological evaluation."""
    train, test = _split(series, test_fraction)
    x_train = np.arange(len(train)).reshape(-1, 1)
    model = LinearRegression().fit(x_train, train.to_numpy())

    x_test = np.arange(len(train), len(train) + len(test)).reshape(-1, 1)
    test_pred = model.predict(x_test)
    metrics = _evaluate(test.to_numpy(), test_pred)

    # Refit on all data for the future forecast
    full_model = LinearRegression().fit(
        np.arange(len(series)).reshape(-1, 1), series.to_numpy()
    )
    x_future = np.arange(len(series), len(series) + horizon).reshape(-1, 1)
    future = full_model.predict(x_future)

    # Interval from residual std on the full fit
    resid = series.to_numpy() - full_model.predict(np.arange(len(series)).reshape(-1, 1))
    sigma = float(np.std(resid))
    lower = future - 1.96 * sigma
    upper = future + 1.96 * sigma

    return {
        "method": "Linear Regression",
        "test_predictions": test_pred,
        "future_predictions": future,
        "lower": lower,
        "upper": upper,
        "metrics": metrics,
        "model": full_model,
        "train_size": int(len(train)),
    }


def forecast_arima(series: pd.Series, horizon: int = 24,
                   test_fraction: float = 0.2) -> dict:
    """ARIMA forecast (order chosen by data length)."""
    from statsmodels.tsa.arima.model import ARIMA

    train, test = _split(series, test_fraction)
    n = len(train)
    order = (2, 1, 2) if n >= 60 else (1, 1, 1)

    fit = ARIMA(train.to_numpy(), order=order).fit()
    test_pred = fit.forecast(steps=len(test))
    metrics = _evaluate(test.to_numpy(), np.asarray(test_pred))

    full_fit = ARIMA(series.to_numpy(), order=order).fit()
    fc = full_fit.get_forecast(steps=horizon)
    future = np.asarray(fc.predicted_mean)
    ci = np.asarray(fc.conf_int(alpha=0.05))
    lower = ci[:, 0]
    upper = ci[:, 1]

    return {
        "method": f"ARIMA{order}",
        "test_predictions": np.asarray(test_pred),
        "future_predictions": future,
        "lower": lower,
        "upper": upper,
        "metrics": metrics,
        "model": full_fit,
        "train_size": int(len(train)),
    }


def forecast_seasonal_naive(series: pd.Series, horizon: int = 24,
                            test_fraction: float = 0.2) -> dict:
    """Seasonal-naive baseline: repeat the last 12 observed months."""
    train, test = _split(series, test_fraction)
    last_year = train.iloc[-12:].to_numpy()
    test_pred = np.tile(last_year, int(np.ceil(len(test) / 12)))[: len(test)]
    metrics = _evaluate(test.to_numpy(), test_pred)

    last_year_full = series.iloc[-12:].to_numpy()
    future = np.tile(last_year_full, int(np.ceil(horizon / 12)))[:horizon]
    sigma = float(np.std(series.to_numpy() - np.tile(last_year_full, int(np.ceil(len(series) / 12)))[: len(series)]))
    return {
        "method": "Seasonal-naive baseline",
        "test_predictions": test_pred,
        "future_predictions": future,
        "lower": future - 1.96 * sigma,
        "upper": future + 1.96 * sigma,
        "metrics": metrics,
        "model": None,
        "train_size": int(len(train)),
    }


FORECAST_METHODS = {
    "Linear Regression": forecast_linear_regression,
    "ARIMA": forecast_arima,
    "Seasonal-naive": forecast_seasonal_naive,
}


def run_forecast(df: pd.DataFrame, indicator: str, region: str | None = None,
                 method: str = "Linear Regression", horizon: int = 24) -> dict:
    """Run a forecast for one indicator/region with full metadata."""
    sub = df if region is None else df[df["region"] == region]
    sub = sub.sort_values("date")
    series = sub[indicator].reset_index(drop=True)
    if len(series) < 24:
        raise ValueError(
            f"Insufficient data for forecasting: {len(series)} observations "
            "(at least 24 monthly records required)."
        )
    fn = FORECAST_METHODS.get(method)
    if fn is None:
        raise ValueError(f"Unknown forecasting method: {method}")
    result = fn(series, horizon=horizon)

    # Build a tidy forecast table
    last_date = sub["date"].max()
    future_dates = pd.date_range(last_date + pd.offsets.MonthBegin(1), periods=horizon, freq="MS")
    test_dates = sub["date"].iloc[-len(result["test_predictions"]):].to_numpy()
    result["future_dates"] = future_dates
    result["test_dates"] = test_dates
    result["test_actual"] = series.iloc[-len(result["test_predictions"]):].to_numpy()
    result["indicator"] = indicator
    result["region"] = region or "All regions"
    result["history_dates"] = sub["date"].to_numpy()
    result["history_values"] = series.to_numpy()
    return result


def save_model(model, path: str) -> None:
    """Persist a fitted model with joblib."""
    joblib.dump(model, path)


def load_model(path: str):
    """Load a persisted model with joblib."""
    return joblib.load(path)
