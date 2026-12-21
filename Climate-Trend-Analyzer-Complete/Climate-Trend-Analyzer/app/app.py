"""
Climate Trend Analyzer — Streamlit dashboard.

Run:  streamlit run app/app.py

Pages:
  1. Overview Dashboard
  2. Dataset Management
  3. Temperature Analysis
  4. Rainfall Analysis
  5. Seasonal Analysis
  6. Climate Correlation
  7. Anomaly Detection
  8. Climate Forecasting
  9. Regional Comparison
  10. Reports and Insights
  11. Project Information
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import streamlit as st

from src.data.dataset_generator import generate_synthetic_climate_data
from src.data.loader import load_dataset, validate_dataset
from src.preprocessing.cleaner import clean_dataset
from src.analytics.eda import (
    summary_statistics,
    monthly_pattern,
    yearly_comparison,
    correlation_matrix,
    key_findings,
)
from src.trends.trend_analysis import trend_summary, add_moving_average, year_over_year
from src.anomalies.detector import detect_anomalies
from src.forecasting.forecaster import run_forecast
from src.reporting.report_generator import generate_analysis_report
from src.visualization import charts

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH = os.path.join(BASE, "data", "raw", "climate_data.csv")

st.set_page_config(
    page_title="Climate Trend Analyzer",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = [
    "Overview Dashboard",
    "Dataset Management",
    "Temperature Analysis",
    "Rainfall Analysis",
    "Seasonal Analysis",
    "Climate Correlation",
    "Anomaly Detection",
    "Climate Forecasting",
    "Regional Comparison",
    "Reports and Insights",
    "Project Information",
]


# ---------------------------------------------------------------------------
# Data access (cached)
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading climate data ...")
def get_clean_data() -> tuple[pd.DataFrame, dict]:
    """Load the bundled dataset (generate if missing) and clean it."""
    if not os.path.exists(RAW_PATH):
        os.makedirs(os.path.dirname(RAW_PATH), exist_ok=True)
        generate_synthetic_climate_data().to_csv(RAW_PATH, index=False)
    raw = load_dataset(path=RAW_PATH)
    clean, quality = clean_dataset(raw)
    return clean, quality


def indicator_options(df: pd.DataFrame) -> list[str]:
    return [c for c in ["temperature", "rainfall", "humidity", "co2", "sea_level", "wind_speed"]
            if c in df.columns]


def region_options(df: pd.DataFrame) -> list[str]:
    if "region" not in df.columns:
        return ["All regions"]
    return ["All regions"] + sorted(df["region"].unique().tolist())


def filter_region(df: pd.DataFrame, region: str) -> pd.DataFrame:
    if region == "All regions" or "region" not in df.columns:
        return df
    return df[df["region"] == region]


def caption_data_source(df: pd.DataFrame):
    sources = df["data_source"].unique().tolist() if "data_source" in df.columns else []
    if sources and all(s == "synthetic_simulation" for s in sources):
        st.caption(
            "⚠️ This dataset is **synthetic simulation data** generated for demonstration. "
            "It is not real historical observation."
        )
    elif sources:
        st.caption(f"Data source(s): {', '.join(map(str, sources))}")


# ---------------------------------------------------------------------------
# Page 1: Overview Dashboard
# ---------------------------------------------------------------------------
def page_overview(df: pd.DataFrame, quality: dict):
    st.header("🌍 Climate Trend Analyzer — Overview Dashboard")
    st.markdown(
        "Analyze historical climate data to identify long-term temperature changes, "
        "rainfall patterns, seasonal shifts, CO₂ trends, sea-level changes, anomalies "
        "and future patterns through statistical forecasting."
    )
    caption_data_source(df)

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total observations", f"{len(df):,}")
    c2.metric("Regions", df["region"].nunique() if "region" in df.columns else 1)
    cov = quality.get("date_coverage", {})
    c3.metric("Date coverage", f"{cov.get('start', '—')} → {cov.get('end', '—')}")
    if "temperature" in df.columns:
        c4.metric("Avg temperature (°C)", f"{df['temperature'].mean():.2f}")
    if "rainfall" in df.columns:
        c5.metric("Avg rainfall (mm/mo)", f"{df['rainfall'].mean():.1f}")

    st.subheader("Latest available observations")
    latest = df.sort_values("date").groupby("region").tail(1) if "region" in df.columns \
        else df.sort_values("date").tail(1)
    st.dataframe(latest, use_container_width=True)

    st.subheader("Climate summary indicators")
    st.dataframe(summary_statistics(df), use_container_width=True)

    st.subheader("Important analytical findings")
    for finding in key_findings(df):
        st.markdown(f"- {finding}")

    st.subheader("Temperature trend at a glance")
    st.pyplot(charts.temperature_trend_with_moving_average(df), use_container_width=True)


# ---------------------------------------------------------------------------
# Page 2: Dataset Management
# ---------------------------------------------------------------------------
def page_dataset(df: pd.DataFrame, quality: dict):
    st.header("📂 Dataset Management")
    st.markdown("Upload your own CSV, preview the bundled dataset, validate structure, "
                "inspect data quality and export cleaned data.")

    uploaded = st.file_uploader("Upload a climate CSV file", type=["csv"])
    if uploaded is not None:
        try:
            up_df = pd.read_csv(uploaded)
            report = validate_dataset(up_df)
            st.subheader("Uploaded dataset validation")
            st.write(f"Valid: **{report['is_valid']}** | Rows: {report['row_count']} | "
                     f"Indicators found: {', '.join(report['available_indicators']) or 'none'}")
            if report["errors"]:
                for e in report["errors"]:
                    st.error(e)
            st.dataframe(up_df.head(20), use_container_width=True)
            if report["is_valid"]:
                clean_up, q_up = clean_dataset(load_dataset(dataframe=up_df))
                st.subheader("Preprocessing results (uploaded data)")
                st.write(f"Clean records: {q_up['total_records_clean']}")
                for a in q_up["cleaning_actions"]:
                    st.markdown(f"- {a}")
                st.download_button(
                    "Download cleaned uploaded data (CSV)",
                    clean_up.to_csv(index=False),
                    "cleaned_uploaded_data.csv",
                    "text/csv",
                )
        except Exception as exc:  # noqa: BLE001
            st.error(f"Could not read uploaded file: {exc}")

    st.subheader("Bundled dataset preview")
    st.dataframe(df.head(25), use_container_width=True)

    st.subheader("Data quality report")
    q1, q2, q3, q4 = st.columns(4)
    q1.metric("Raw records", quality.get("total_records_raw", 0))
    q2.metric("Clean records", quality.get("total_records_clean", 0))
    q3.metric("Duplicates removed", quality.get("duplicates_found", 0))
    q4.metric("Invalid removed", quality.get("invalid_removed", 0))
    st.write("**Missing values (raw):** " +
             ", ".join(f"{k}: {v}" for k, v in quality.get("missing_values_raw", {}).items()))
    st.write("**Invalid values found:** " +
             ", ".join(f"{k}: {v}" for k, v in quality.get("invalid_found", {}).items()))
    st.write("**Missing values filled:** " +
             ", ".join(f"{k}: {v}" for k, v in quality.get("missing_filled", {}).items()))
    st.write("**Cleaning actions performed:**")
    for action in quality.get("cleaning_actions", []):
        st.markdown(f"- {action}")

    st.subheader("Export cleaned data")
    st.download_button(
        "Download cleaned dataset (CSV)",
        df.to_csv(index=False),
        "cleaned_climate_data.csv",
        "text/csv",
    )


# ---------------------------------------------------------------------------
# Page 3: Temperature Analysis
# ---------------------------------------------------------------------------
def page_temperature(df: pd.DataFrame):
    st.header("🌡️ Temperature Analysis")
    region = st.selectbox("Region", region_options(df))
    sub = filter_region(df, region)

    st.subheader("Historical temperature trend")
    st.pyplot(charts.temperature_trend(sub, None if region == "All regions" else region),
              use_container_width=True)

    st.subheader("Temperature distribution")
    st.pyplot(charts.distribution_chart(sub, "temperature"), use_container_width=True)

    st.subheader("Monthly temperature pattern")
    st.pyplot(charts.monthly_pattern_chart(sub, "temperature"), use_container_width=True)
    st.dataframe(monthly_pattern(sub, "temperature"), use_container_width=True)

    st.subheader("Yearly temperature comparison")
    st.pyplot(charts.yearly_comparison_chart(sub, "temperature"), use_container_width=True)

    st.subheader("Moving average (12-month rolling mean)")
    st.pyplot(charts.temperature_trend_with_moving_average(sub), use_container_width=True)

    st.subheader("Year-over-year change")
    st.dataframe(year_over_year(sub, "temperature"), use_container_width=True)

    st.subheader("Trend statistics (Mann-Kendall + linear trend)")
    t = trend_summary(sub, "temperature")
    st.write(
        f"Slope: **{t['slope_per_year']:.4f} °C/year** | R²: {t['r_squared']:.3f} | "
        f"Mann-Kendall direction: **{t['mann_kendall']['direction']}** "
        f"(tau={t['mann_kendall']['tau']:.3f}, p={t['mann_kendall']['p_value']:.4f})"
    )


# ---------------------------------------------------------------------------
# Page 4: Rainfall Analysis
# ---------------------------------------------------------------------------
def page_rainfall(df: pd.DataFrame):
    st.header("🌧️ Rainfall Analysis")
    if "rainfall" not in df.columns:
        st.warning("Rainfall data is not available in the current dataset.")
        return
    region = st.selectbox("Region", region_options(df))
    sub = filter_region(df, region)

    st.subheader("Monthly and annual rainfall")
    st.pyplot(charts.rainfall_analysis_chart(sub), use_container_width=True)

    st.subheader("Rainfall distribution")
    st.pyplot(charts.distribution_chart(sub, "rainfall"), use_container_width=True)

    st.subheader("Monthly rainfall pattern")
    st.pyplot(charts.monthly_pattern_chart(sub, "rainfall"), use_container_width=True)
    st.dataframe(monthly_pattern(sub, "rainfall"), use_container_width=True)

    st.subheader("Yearly rainfall comparison")
    st.pyplot(charts.yearly_comparison_chart(sub, "rainfall"), use_container_width=True)

    st.subheader("Unusually high / low rainfall (Z-score anomalies)")
    anomalies = detect_anomalies(sub, "rainfall", method="zscore", threshold=2.0)
    if anomalies.empty:
        st.info("No unusual rainfall observations detected with the current threshold.")
    else:
        st.dataframe(anomalies, use_container_width=True)


# ---------------------------------------------------------------------------
# Page 5: Seasonal Analysis
# ---------------------------------------------------------------------------
def page_seasonal(df: pd.DataFrame):
    st.header("🗓️ Seasonal Analysis")
    indicator = st.selectbox("Indicator", indicator_options(df))
    region = st.selectbox("Region", region_options(df))
    sub = filter_region(df, region)

    st.subheader(f"Seasonal pattern: {indicator.title()}")
    st.pyplot(charts.monthly_pattern_chart(sub, indicator), use_container_width=True)
    st.dataframe(monthly_pattern(sub, indicator), use_container_width=True)

    st.subheader("Seasonal heatmap (month × year)")
    st.pyplot(charts.seasonal_heatmap(sub, indicator), use_container_width=True)

    st.subheader("Monthly comparison table")
    st.dataframe(yearly_comparison(sub, indicator).head(50), use_container_width=True)


# ---------------------------------------------------------------------------
# Page 6: Climate Correlation
# ---------------------------------------------------------------------------
def page_correlation(df: pd.DataFrame):
    st.header("🔗 Climate Correlation")
    st.markdown("Correlation measures linear association only — it does **not** prove causation.")

    st.subheader("Correlation matrix")
    st.dataframe(correlation_matrix(df), use_container_width=True)

    st.subheader("Correlation heatmap")
    st.pyplot(charts.correlation_heatmap(df), use_container_width=True)

    cols = indicator_options(df)
    if len(cols) >= 2:
        x = st.selectbox("X indicator", cols, index=0)
        y = st.selectbox("Y indicator", cols, index=1 if len(cols) > 1 else 0)
        st.subheader(f"{y.title()} vs {x.title()}")
        st.pyplot(charts.scatter_relationship(df, x, y), use_container_width=True)
        st.write(f"Pearson correlation (r) = **{df[x].corr(df[y]):.3f}**")


# ---------------------------------------------------------------------------
# Page 7: Anomaly Detection
# ---------------------------------------------------------------------------
def page_anomalies(df: pd.DataFrame):
    st.header("⚠️ Anomaly Detection")
    st.markdown(
        "A **statistical anomaly** is an observation that is unusual relative to the dataset. "
        "It is not automatically a verified extreme-weather event."
    )
    indicator = st.selectbox("Climate indicator", indicator_options(df))
    method_label = st.selectbox(
        "Detection method",
        ["Z-score", "IQR", "Rolling deviation", "Isolation Forest"],
    )
    method_map = {"Z-score": "zscore", "IQR": "iqr", "Rolling deviation": "rolling",
                  "Isolation Forest": "isolation_forest"}
    threshold = st.slider("Threshold (Z-score based methods)", 1.5, 3.5, 2.0, 0.1)

    anomalies = detect_anomalies(df, indicator, method=method_map[method_label],
                                 threshold=threshold)
    st.subheader("Detected anomalies")
    st.write(f"Total anomalies detected: **{len(anomalies)}**")
    if not anomalies.empty:
        st.pyplot(charts.anomaly_chart(df, anomalies, indicator), use_container_width=True)
        st.subheader("Anomaly results table")
        st.dataframe(anomalies, use_container_width=True)
        st.download_button(
            "Download anomalies (CSV)",
            anomalies.to_csv(index=False),
            "anomalies.csv",
            "text/csv",
        )
    else:
        st.info("No anomalies detected with the selected settings.")


# ---------------------------------------------------------------------------
# Page 8: Climate Forecasting
# ---------------------------------------------------------------------------
def page_forecast(df: pd.DataFrame):
    st.header("🔮 Climate Forecasting")
    st.markdown(
        "Forecasts use chronological train/test splits (no future-data leakage) and are "
        "evaluated with MAE and RMSE against a seasonal-naive baseline. "
        "These are statistical extrapolations, **not** physical climate projections."
    )
    indicator = st.selectbox("Indicator to forecast", indicator_options(df))
    regions = sorted(df["region"].unique().tolist()) if "region" in df.columns else ["All regions"]
    region = st.selectbox("Region (forecasting is per-region)", regions)
    st.caption("Forecasting a single region keeps the time series meaningful; "
               "pooling regions with different base climates would distort the model.")
    method = st.selectbox("Forecasting method",
                          ["Linear Regression", "ARIMA", "Seasonal-naive"])
    horizon = st.slider("Forecast horizon (months)", 6, 36, 24, 6)

    try:
        result = run_forecast(df, indicator, region=None if region == "All regions" else region,
                              method=method, horizon=horizon)
        # Seasonal-naive baseline comparison for context
        if method != "Seasonal-naive":
            base = run_forecast(df, indicator,
                                region=None if region == "All regions" else region,
                                method="Seasonal-naive", horizon=horizon)
            st.write(
                f"Seasonal-naive baseline on the same test set: "
                f"MAE={base['metrics']['mae']:.3f}, RMSE={base['metrics']['rmse']:.3f} "
                f"(compare with the selected method above)."
            )
    except ValueError as exc:
        st.warning(str(exc))
        return

    st.subheader("Historical observations and forecast")
    st.pyplot(charts.forecast_chart(result), use_container_width=True)

    m = result["metrics"]
    st.subheader("Model evaluation (chronological test set)")
    e1, e2, e3 = st.columns(3)
    e1.metric("MAE", f"{m['mae']:.3f}")
    e2.metric("RMSE", f"{m['rmse']:.3f}")
    e3.metric("Test observations", m["n_test"])

    st.subheader("Forecast assumptions")
    st.markdown(
        f"- Method: **{result['method']}** trained on {result['train_size']} observations.\n"
        "- Train/test split is chronological; no future data leaks into training.\n"
        "- 95% intervals reflect residual/model uncertainty, not guaranteed outcomes.\n"
        "- Forecasted values are labelled separately from historical observations."
    )

    st.subheader("Forecast table")
    fc_df = pd.DataFrame(
        {
            "date": result["future_dates"],
            "forecast": result["future_predictions"],
            "lower_95": result["lower"],
            "upper_95": result["upper"],
        }
    )
    st.dataframe(fc_df, use_container_width=True)
    st.download_button(
        "Download forecast (CSV)",
        fc_df.to_csv(index=False),
        "forecast.csv",
        "text/csv",
    )


# ---------------------------------------------------------------------------
# Page 9: Regional Comparison
# ---------------------------------------------------------------------------
def page_regional(df: pd.DataFrame):
    st.header("🗺️ Regional Comparison")
    if "region" not in df.columns:
        st.warning("Regional data is not available in the current dataset.")
        return
    indicator = st.selectbox("Indicator", indicator_options(df))

    st.subheader(f"Regional comparison: {indicator.title()}")
    st.pyplot(charts.regional_comparison_chart(df, indicator), use_container_width=True)

    st.subheader("Regional summary statistics")
    summary = df.groupby("region")[indicator].agg(["mean", "min", "max", "std"]).round(2)
    st.dataframe(summary, use_container_width=True)

    st.subheader("Yearly comparison by region")
    st.dataframe(yearly_comparison(df, indicator), use_container_width=True)


# ---------------------------------------------------------------------------
# Page 10: Reports and Insights
# ---------------------------------------------------------------------------
def page_reports(df: pd.DataFrame, quality: dict):
    st.header("📊 Reports and Insights")
    st.subheader("Climate analysis summary")
    for finding in key_findings(df):
        st.markdown(f"- {finding}")

    st.subheader("Major trends")
    for ind in ["temperature", "rainfall", "co2", "sea_level"]:
        if ind in df.columns:
            t = trend_summary(df, ind)
            st.markdown(
                f"- **{ind.title()}**: {t['slope_per_year']:+.4f}/year, "
                f"Mann-Kendall {t['mann_kendall']['direction']} "
                f"(p={t['mann_kendall']['p_value']:.4f})"
            )

    st.subheader("Anomaly findings")
    anomalies = detect_anomalies(df, "temperature", method="zscore", threshold=2.0)
    st.write(f"Temperature anomalies detected (Z-score ≥ 2): **{len(anomalies)}**")
    if not anomalies.empty:
        st.dataframe(anomalies.head(20), use_container_width=True)

    st.subheader("Forecast summary")
    try:
        fc = run_forecast(df, "temperature", method="Linear Regression", horizon=12)
        m = fc["metrics"]
        st.write(f"Temperature forecast ({fc['method']}): MAE={m['mae']:.3f}, RMSE={m['rmse']:.3f} "
                 f"on {m['n_test']} test observations.")
    except ValueError as exc:
        st.warning(str(exc))

    st.subheader("Downloadable analytical report")
    report = generate_analysis_report(df, quality)
    st.download_button(
        "Download full report (Markdown)",
        report,
        "climate_analysis_report.md",
        "text/markdown",
    )
    st.markdown("---")
    st.code(report[:4000], language="markdown")


# ---------------------------------------------------------------------------
# Page 11: Project Information
# ---------------------------------------------------------------------------
def page_info():
    st.header("ℹ️ Project Information")
    st.markdown(
        """
**Project objective:** Analyze historical environmental and climate data to identify
long-term temperature changes, rainfall patterns, seasonal shifts, humidity trends,
CO₂ concentration trends, sea-level changes, unusual events, indicator relationships
and future patterns through statistical forecasting.

**Problem statement:** Raw climate records are messy, incomplete and hard to interpret.
Decision-makers in agriculture, energy, urban planning and environmental research need
tools that convert raw observations into trustworthy trends, anomalies and forecasts.

**Industry relevance:** Environmental research, climate analytics, agriculture/Agritech,
energy & utilities, urban planning, environmental consulting, sustainability analysis,
disaster-risk assessment and public policy. Organizations such as NASA, NOAA and the
United Nations illustrate the broader climate-data ecosystem (no integration is claimed).

**Architecture:** Dataset → Preprocessing → EDA → Trend analysis → Anomaly detection →
Forecasting → Visualization → Reporting, implemented as modular Python packages
(`src/data`, `src/preprocessing`, `src/analytics`, `src/trends`, `src/anomalies`,
`src/forecasting`, `src/visualization`, `src/reporting`) served by this Streamlit app.

**Methodology:**
- Preprocessing: date parsing, duplicate removal, invalid-value removal, per-region
  time interpolation for missing values.
- Trends: moving averages, linear regression slope, Mann-Kendall test.
- Anomalies: Z-score, IQR, rolling deviation, Isolation Forest.
- Forecasting: Linear Regression, ARIMA, seasonal-naive baseline; chronological
  train/test split; MAE/RMSE evaluation.

**Technology stack:** Python 3.12, Pandas, NumPy, Matplotlib, Seaborn, Plotly,
Scikit-learn, Statsmodels, Streamlit, Joblib, Pytest. CPU-only; no GPU required.

**Data limitations:** The bundled dataset is synthetic simulation data for demonstration.
It must not be treated as real historical observation. Replace `data/raw/climate_data.csv`
with verified public data (NASA Earth Data, NOAA Climate Data Online, Berkeley Earth,
Our World in Data, Kaggle) for real-world analysis. Correlation does not imply causation.

**Future improvements:** Advanced time-series forecasting (SARIMA/Prophet), satellite
data integration, city-level analysis, geospatial visualization, extreme-event analysis,
climate-risk scoring, additional indicators, automated reporting, live data integration.
"""
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    df, quality = get_clean_data()

    st.sidebar.title("🌍 Climate Trend Analyzer")
    st.sidebar.markdown("Historical climate data → trends, anomalies & forecasts")
    page = st.sidebar.radio("Navigate", PAGES)
    st.sidebar.markdown("---")
    st.sidebar.caption("Developed by Mohammad Tashfeen")

    if page == "Overview Dashboard":
        page_overview(df, quality)
    elif page == "Dataset Management":
        page_dataset(df, quality)
    elif page == "Temperature Analysis":
        page_temperature(df)
    elif page == "Rainfall Analysis":
        page_rainfall(df)
    elif page == "Seasonal Analysis":
        page_seasonal(df)
    elif page == "Climate Correlation":
        page_correlation(df)
    elif page == "Anomaly Detection":
        page_anomalies(df)
    elif page == "Climate Forecasting":
        page_forecast(df)
    elif page == "Regional Comparison":
        page_regional(df)
    elif page == "Reports and Insights":
        page_reports(df, quality)
    elif page == "Project Information":
        page_info()

    st.markdown("---")
    st.caption("Developed by Mohammad Tashfeen | Climate Trend Analyzer")


if __name__ == "__main__":
    main()
