# 🌍 Climate Trend Analyzer

A comprehensive data science project that analyzes historical climate data to identify
long-term temperature changes, rainfall patterns, seasonal shifts, humidity trends,
CO₂ concentration trends, sea-level changes, unusual climate events and future patterns
through statistical forecasting — presented through an interactive Streamlit dashboard.

> ⚠️ **Data note:** The bundled dataset (`data/raw/climate_data.csv`) is **synthetic
> simulation data** generated for demonstration. It is clearly labelled
> `synthetic_simulation` and must not be treated as real historical observation.
> Replace it with verified public data (NASA Earth Data, NOAA Climate Data Online,
> Berkeley Earth, Our World in Data, Kaggle) for real-world analysis.

---

## 📋 Project Overview

**What is a Climate Trend Analyzer?**
A system that takes raw climate records (temperature, rainfall, humidity, CO₂,
sea level, wind) and converts them into meaningful trends, anomalies and forecasts
that support environmental monitoring, agricultural planning, infrastructure decisions
and sustainability initiatives.

**Problem statement:** Raw climate records are messy, incomplete and hard to interpret.
Decision-makers in agriculture, energy, urban planning and environmental research need
tools that convert raw observations into trustworthy trends, anomalies and forecasts.

**Industry relevance:** Environmental research, climate analytics, agriculture/Agritech,
energy & utilities, urban planning, environmental consulting, sustainability analysis,
disaster-risk assessment and public policy. Organizations such as NASA, NOAA and the
United Nations illustrate the broader climate-data ecosystem (no integration is claimed).

---

## ✨ Features

| Area | Implemented functionality |
|---|---|
| Data management | CSV upload, flexible column mapping, structural validation, data-quality report, cleaned-data export |
| Preprocessing | Date parsing, duplicate removal, invalid-value removal, per-region time interpolation for missing values |
| EDA | Summary statistics, monthly/yearly patterns, seasonal heatmaps, distribution charts |
| Trend analysis | Moving averages, linear trend slope, Mann-Kendall significance test, year-over-year change |
| Anomaly detection | Seasonal-aware Z-score, IQR, rolling deviation, Isolation Forest — with severity classification |
| Forecasting | Linear Regression, ARIMA, seasonal-naive baseline; chronological train/test split; MAE/RMSE evaluation; 95% intervals |
| Visualization | Matplotlib, Seaborn heatmaps, Plotly interactive charts |
| Reporting | Auto-generated Markdown analytical report, anomaly/forecast CSV exports |
| Dashboard | 11-page Streamlit application with working navigation and controls |

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Main programming language |
| Pandas | Climate data processing |
| NumPy | Numerical calculations |
| Matplotlib | Statistical visualizations |
| Seaborn | Heatmaps and statistical analysis |
| Plotly | Interactive charts |
| Scikit-learn | Machine learning and anomaly detection |
| Statsmodels | Time-series analysis and forecasting (ARIMA) |
| Streamlit | Interactive dashboard |
| Joblib | Model persistence |
| Pytest | Automated testing |

CPU-based processing only — no GPU required. No paid APIs, no hardware required.

---

## 🏗️ Architecture

```
Dataset (CSV) ──► Preprocessing ──► EDA ──► Trend Analysis ──► Anomaly Detection
                                                              │
Forecasting ◄─────────────────────────────────────────────────┘
     │
     ▼
Visualization & Reporting ──► Streamlit Dashboard (11 pages)
```

| Module | Responsibility |
|---|---|
| `src/data/` | Synthetic dataset generation, loading, column validation |
| `src/preprocessing/` | Cleaning pipeline, data-quality report, aggregations |
| `src/analytics/` | EDA statistics, seasonal patterns, correlations, key findings |
| `src/trends/` | Moving averages, linear trend, Mann-Kendall test |
| `src/anomalies/` | Z-score, IQR, rolling deviation, Isolation Forest |
| `src/forecasting/` | Linear Regression, ARIMA, seasonal-naive; MAE/RMSE evaluation |
| `src/visualization/` | Matplotlib/Seaborn/Plotly charts |
| `src/reporting/` | Markdown report generation, CSV exports |
| `app/app.py` | Streamlit dashboard (11 pages) |

---

## 📁 Folder Structure

```
Climate-Trend-Analyzer/
├── app/
│   └── app.py                  # Streamlit dashboard
├── src/
│   ├── data/                   # Dataset generation + loading
│   ├── preprocessing/          # Cleaning pipeline
│   ├── analytics/              # EDA
│   ├── trends/                 # Trend analysis
│   ├── anomalies/              # Anomaly detection
│   ├── forecasting/            # Forecasting models
│   ├── visualization/          # Charts
│   └── reporting/              # Report generation
├── data/
│   ├── raw/                    # Raw (synthetic) dataset
│   └── processed/              # Cleaned dataset
├── models/                     # Persisted model artifacts
├── outputs/
│   ├── reports/                # Analytical report
│   ├── analysis/               # Anomaly tables
│   └── forecasts/              # Forecast tables
├── images/
│   ├── screenshots/            # Genuine app screenshots (Playwright)
│   └── graphs/                 # Analytical charts
├── tests/                      # Pytest suite (28 tests)
├── notebooks/                  # Jupyter analysis notebook
├── docs/                       # Methodology, data dictionary, guides
├── scripts/                    # Screenshot automation
├── main.py                     # End-to-end CLI pipeline
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 📊 Dataset Details

- **Records:** 2,168 raw → 2,153 clean (monthly, 1980–2024)
- **Regions:** North India, Central Europe, East Coast USA, Southeast Asia
- **Indicators:** temperature (°C), rainfall (mm/month), humidity (%), CO₂ (ppm),
  sea level (mm), wind speed (m/s)
- **Data quality issues injected for demonstration:** 8 duplicates, 7 physically
  impossible values, 72 missing values — all handled by the cleaning pipeline
- **Controlled anomalies:** heatwaves, cold snaps, extreme rainfall, droughts

See [`docs/data_dictionary.md`](docs/data_dictionary.md) for full column definitions.

---

## 🚀 Installation & Execution

### Requirements
- Python 3.12 (3.10+ works)
- 4 GB RAM minimum (CPU only)

### Install

```bash
# Windows
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Run the end-to-end pipeline (data → report)

```bash
python main.py
```

This generates the dataset, cleans it, runs trend/anomaly/forecast analysis,
writes charts to `images/graphs/` and the report to `outputs/reports/`.

### Run the dashboard

```bash
streamlit run app/app.py
```

Open the printed local URL (usually http://localhost:8501).

### Run tests

```bash
python -m pytest tests/ -v
```

### Regenerate screenshots (optional)

```bash
# Terminal 1: streamlit run app/app.py --server.port 8501
# Terminal 2:
python scripts/capture_screenshots.py
```

---

## 📈 Key Findings (from the bundled synthetic dataset)

- Average temperature shows a warming trend: **18.98 °C (first 5 years) → 19.86 °C
  (last 5 years)**, a change of **+0.88 °C**; linear slope ≈ **+0.026 °C/year**.
- CO₂ concentration rose from **339.8 ppm (1980)** to **447.1 ppm (2024)** (+107.3 ppm),
  slope ≈ **+2.45 ppm/year** (Mann-Kendall p < 0.001).
- Sea level rose by **180.6 mm** over the study period (≈ +4.12 mm/year, p < 0.001).
- **87 temperature anomalies** detected with the seasonal-aware Z-score method,
  including high-severity heatwave/cold-snap months.
- Rainfall–humidity correlation **r = 0.61** (correlation does not imply causation).
- Forecasting: the seasonal-naive baseline (MAE ≈ 1.13 °C) outperforms plain linear
  trend extrapolation (MAE ≈ 5.15 °C) on temperature — seasonality matters.

Full details: [`outputs/reports/analysis_report.md`](outputs/reports/analysis_report.md)

---

## 📸 Screenshots

| Dashboard overview | Dataset & data quality |
|---|---|
| ![Overview](images/screenshots/01_dashboard_overview.png) | ![Dataset](images/screenshots/02_dataset_preview.png) |

| Temperature trend | Rainfall analysis |
|---|---|
| ![Temperature](images/screenshots/03_temperature_trend.png) | ![Rainfall](images/screenshots/04_rainfall_analysis.png) |

| Seasonal patterns | Correlation |
|---|---|
| ![Seasonal](images/screenshots/05_seasonal_patterns.png) | ![Correlation](images/screenshots/06_correlation_analysis.png) |

| Anomaly detection | Forecasting |
|---|---|
| ![Anomalies](images/screenshots/07_anomaly_detection.png) | ![Forecast](images/screenshots/08_climate_forecast.png) |

| Regional comparison | Insights & project info |
|---|---|
| ![Regional](images/screenshots/09_regional_comparison.png) | ![Info](images/screenshots/11_project_information.png) |

Analytical charts generated from processed data are in [`images/graphs/`](images/graphs/).

---

## 🔬 Methodology (summary)

- **Preprocessing:** date parsing, duplicate removal, physically-impossible-value
  removal, per-region time interpolation for missing values.
- **Trends:** 12-month moving averages, least-squares linear slope, Mann-Kendall test
  (computed per region and averaged — pooling regions with different base climates
  would distort the trend).
- **Anomalies:** seasonal-aware Z-score (vs. monthly climatology), IQR fences,
  rolling-mean deviation, Isolation Forest; severity = Mild/Moderate/High.
- **Forecasting:** Linear Regression, ARIMA, seasonal-naive baseline with a
  chronological train/test split (no future leakage), evaluated by MAE/RMSE.
  Forecasts are statistical extrapolations, not physical climate projections.

See [`docs/methodology.md`](docs/methodology.md) for details.

---

## ⚠️ Limitations

- Bundled data is **synthetic** — results demonstrate the pipeline, not real climate.
- Monthly regional data only; no city-level or daily resolution.
- Correlation does not imply causation.
- Simple statistical models (no deep learning, no physical climate models).
- No live data integration.

## 🔮 Future Improvements

Advanced time-series forecasting (SARIMA/Prophet), satellite data integration,
city-level analysis, geospatial visualization, extreme-event analysis, climate-risk
scoring, additional indicators, automated reporting, live data integration.

---

## 🚀 Deploy on Render (Free)

This project can be hosted on Render's **Free** web-service plan.

- **Root Directory:** `Climate-Trend-Analyzer-Complete/Climate-Trend-Analyzer`
- **Runtime:** Python 3.12.8 (pinned in `.python-version`)
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `streamlit run app/app.py --server.address 0.0.0.0 --server.port $PORT --server.headless true`
- **Health Check Path:** `/_stcore/health`
- **Region:** Singapore
- **Plan:** Free

Connect the GitHub repository to Render, select the `main` branch, and use the
settings above. Automatic deployment on new commits can remain enabled. The Free
plan may spin down after inactivity, so the first visit after a quiet period can
take longer to start.

---

## 🐙 GitHub Publishing

See [`docs/github_guide.md`](docs/github_guide.md) for step-by-step publishing
instructions, commit-message examples and repository topics.

**Repository name:** `Climate-Trend-Analyzer`
**Description:** Data science project analyzing historical climate data — trends,
anomalies and statistical forecasting with an interactive Streamlit dashboard.
**Topics:** `data-science`, `climate-data`, `time-series`, `streamlit`, `pandas`,
`forecasting`, `anomaly-detection`, `python`, `data-analysis`, `environmental-data`

---

## 👤 Author

**Developed by Mohammad Tashfeen**

Resume bullets, LinkedIn description and interview preparation material are in
[`docs/presentation.md`](docs/presentation.md).
