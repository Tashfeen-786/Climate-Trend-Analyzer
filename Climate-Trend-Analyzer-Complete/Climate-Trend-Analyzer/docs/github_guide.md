# GitHub Publishing Guide

## Repository setup

- **Repository name:** `Climate-Trend-Analyzer`
- **Description:** Data science project analyzing historical climate data — trends,
  anomalies and statistical forecasting with an interactive Streamlit dashboard.
- **Topics:** `data-science`, `climate-data`, `time-series`, `streamlit`, `pandas`,
  `forecasting`, `anomaly-detection`, `python`, `data-analysis`, `environmental-data`
- Pin the repository on your profile after publishing.

## Step-by-step commands

```bash
# 1. Initialize and commit locally
cd Climate-Trend-Analyzer
git init
git add .
git commit -m "feat: complete Climate Trend Analyzer project"

# 2. Create the repository on GitHub (web UI or CLI)
#    GitHub → New repository → name: Climate-Trend-Analyzer → Public → Create

# 3. Connect and push
git remote add origin https://github.com/<your-username>/Climate-Trend-Analyzer.git
git branch -M main
git push -u origin main
```

## Meaningful commit-message examples

```
feat: add synthetic climate dataset generator with controlled anomalies
feat: implement preprocessing pipeline with data-quality report
feat: add Mann-Kendall trend analysis and moving averages
feat: implement seasonal-aware Z-score anomaly detection
feat: add ARIMA and seasonal-naive forecasting with MAE/RMSE evaluation
feat: build 11-page Streamlit dashboard
test: add 28 pytest tests for the full pipeline
docs: add README, methodology and data dictionary
chore: add automated Playwright screenshot capture
```

## Proof-building strategy (suggested commit order)

| Stage | Commit | Proof asset |
|---|---|---|
| Day 1 | Project setup + dataset generator | `data/raw/climate_data.csv` preview |
| Day 2 | Preprocessing pipeline | Data-quality report screenshot |
| Day 3 | EDA + charts | `images/graphs/01_01_temperature_trend.png` |
| Day 4 | Trend analysis | Mann-Kendall results table |
| Day 5 | Anomaly detection | `outputs/analysis/anomalies.csv` |
| Day 6 | Forecasting | `images/graphs/06_06_actual_vs_predicted.png` |
| Day 7 | Streamlit dashboard | App screenshots in `images/screenshots/` |
| Day 8 | Tests + documentation | README + `docs/` |

## What to include / exclude

- ✅ Include: source code, datasets, outputs, screenshots, graphs, tests, docs.
- ❌ Exclude: `__pycache__/`, `.venv/`, `.pytest_cache/`, IDE files, secrets
  (already covered by `.gitignore`).
