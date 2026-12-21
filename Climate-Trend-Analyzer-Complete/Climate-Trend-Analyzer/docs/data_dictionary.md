# Data Dictionary

## Bundled dataset: `data/raw/climate_data.csv`

Monthly climate records, 1980–2024, 4 regions. **Synthetic simulation data**
(`data_source = synthetic_simulation`) — not real observations.

| Column | Type | Unit | Description | Required |
|---|---|---|---|---|
| `date` | date | — | First day of the observation month (YYYY-MM-DD) | ✅ |
| `year` | int | — | Calendar year derived from `date` | — |
| `month` | int | 1–12 | Calendar month derived from `date` | — |
| `region` | string | — | Region name (e.g. North India) | — |
| `country` | string | — | Country associated with the region | — |
| `temperature` | float | °C | Monthly mean temperature | ✅ |
| `rainfall` | float | mm/month | Monthly rainfall total | — |
| `humidity` | float | % | Monthly mean relative humidity | — |
| `co2` | float | ppm | Monthly mean atmospheric CO₂ concentration | — |
| `sea_level` | float | mm | Sea level relative to the 1980 baseline | — |
| `wind_speed` | float | m/s | Monthly mean wind speed | — |
| `data_source` | string | — | Provenance label (`synthetic_simulation` for bundled data) | — |

## Accepted column aliases (auto-mapped on load)

| Canonical | Aliases |
|---|---|
| `date` | datetime, timestamp, time |
| `temperature` | temp, avg_temperature, mean_temperature, temperature_c, temp_c, tmean |
| `rainfall` | rain, precipitation, precip, rainfall_mm |
| `humidity` | relative_humidity, rh, humidity_pct |
| `co2` | co2_ppm, carbon_dioxide, co2_concentration |
| `sea_level` | sea_level_mm, sealevel, msl |
| `wind_speed` | wind, windspeed |
| `region` | location, area, city, state |

## Physically plausible ranges (invalid-value detection)

Values outside these ranges are treated as data-entry errors and removed.
Genuine environmental extremes inside these ranges are preserved.

| Indicator | Valid range |
|---|---|
| temperature | −60 … 60 °C |
| rainfall | 0 … 2000 mm |
| humidity | 0 … 100 % |
| co2 | 250 … 600 ppm |
| sea_level | −500 … 1000 mm |
| wind_speed | 0 … 120 m/s |

## Output files

| File | Contents |
|---|---|
| `data/processed/cleaned_data.csv` | Cleaned dataset after preprocessing |
| `outputs/analysis/anomalies.csv` | Detected temperature anomalies (date, region, observed, expected, deviation, z-score, severity, method) |
| `outputs/forecasts/forecast.csv` | Future temperature forecast with 95% interval |
| `outputs/reports/analysis_report.md` | Full analytical report |
| `models/temperature_linear_regression.joblib` | Persisted fitted model (joblib) |
