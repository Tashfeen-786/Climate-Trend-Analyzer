# Resume, LinkedIn & Interview Presentation

## Three strong resume bullet points

- Built **Climate Trend Analyzer**, an end-to-end data science project (Python,
  Pandas, Scikit-learn, Statsmodels, Streamlit) that analyzes 2,153 monthly climate
  records across 4 regions to detect long-term trends, seasonal patterns and
  anomalies.
- Implemented a full analytics pipeline — data validation/cleaning, Mann-Kendall
  trend testing, seasonal-aware anomaly detection (Z-score, IQR, Isolation Forest)
  and time-series forecasting (Linear Regression, ARIMA) evaluated with MAE/RMSE
  on chronological train/test splits.
- Delivered an 11-page interactive Streamlit dashboard with 15+ visualizations,
  auto-generated analytical reports, 28 passing Pytest tests and Playwright-captured
  screenshots as verifiable proof of work.

## LinkedIn project description

🌍 **Climate Trend Analyzer** — a complete data science project analyzing historical
climate data (1980–2024) to identify temperature trends, rainfall patterns, seasonal
shifts, CO₂ and sea-level changes, unusual climate events and future patterns.

🔧 Built with Python, Pandas, NumPy, Matplotlib, Seaborn, Plotly, Scikit-learn,
Statsmodels and Streamlit.

📊 Highlights:
• Full pipeline: data cleaning → EDA → trend analysis (Mann-Kendall) → anomaly
detection (seasonal-aware Z-score, IQR, Isolation Forest) → forecasting
(Linear Regression, ARIMA) with MAE/RMSE evaluation
• 11-page interactive dashboard with CSV upload, regional comparison and
downloadable reports
• 28 automated tests, auto-generated charts and screenshots

⚠️ Bundled data is synthetic simulation data, clearly labelled — the pipeline works
with any real public climate dataset (NASA, NOAA, Berkeley Earth, Our World in Data).

#DataScience #Python #ClimateData #TimeSeries #Streamlit #MachineLearning

## Project overview for recruiters (30 seconds)

"I built a Climate Trend Analyzer that takes historical climate data and turns it
into insights — long-term warming trends, seasonal patterns, unusual weather events
and short-term forecasts. It has a full data pipeline: cleaning, statistical trend
testing, anomaly detection and forecasting, plus an interactive dashboard where
every chart and control works. It's tested with 28 automated tests and documented
end-to-end."

## Simple HR explanation

"I created a system that studies past weather data and shows how climate is changing
over time — whether temperatures are rising, rainfall patterns are shifting, or
unusual events are occurring. It helps people understand environmental patterns and
prepare for future changes, using data instead of guesswork."

## Technical interviewer explanation

"The project is a modular Python pipeline. Data flows from a CSV through validation
and preprocessing — date parsing, duplicate and invalid-value removal, per-region
time interpolation for missing values. Trend analysis uses 12-month moving averages,
least-squares slopes and the Mann-Kendall test, computed per region and averaged so
different climates don't distort each other. Anomaly detection is seasonal-aware:
each observation is compared with its region's monthly climatology using Z-scores,
plus IQR, rolling-deviation and Isolation Forest methods. Forecasting compares
Linear Regression, ARIMA and a seasonal-naive baseline on a chronological train/test
split with MAE/RMSE — no future leakage. Everything is served through an 11-page
Streamlit app with 28 Pytest tests."

## Main skills demonstrated

Python, Pandas, NumPy, Matplotlib, Seaborn, Plotly, Scikit-learn, Statsmodels
(ARIMA), Streamlit, Joblib, Pytest, Playwright, time-series analysis, anomaly
detection, statistical testing (Mann-Kendall), data cleaning/validation,
dashboard development, technical documentation, Git/GitHub workflow.

## Key analytical findings (bundled synthetic dataset)

- Temperature warming: 18.98 °C → 19.86 °C between first and last 5 years (+0.88 °C);
  slope ≈ +0.026 °C/year.
- CO₂: 339.8 → 447.1 ppm (+107.3 ppm), ≈ +2.45 ppm/year, Mann-Kendall p < 0.001.
- Sea level: +180.6 mm over 45 years (≈ +4.12 mm/year, p < 0.001).
- 87 temperature anomalies detected; injected heatwaves/cold snaps flagged High severity.
- Rainfall–humidity correlation r = 0.61.
- Seasonal-naive baseline (MAE ≈ 1.13 °C) beats linear trend extrapolation
  (MAE ≈ 5.15 °C) for temperature forecasting — seasonality dominates.

## Future improvements (proposed, not implemented)

Advanced time-series forecasting (SARIMA/Prophet), satellite data integration,
city-level analysis, geospatial visualization, extreme-event analysis, climate-risk
scoring, additional environmental indicators, automated climate reporting,
live data integration.
