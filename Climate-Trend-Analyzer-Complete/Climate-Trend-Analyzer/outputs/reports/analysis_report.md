# Climate Trend Analysis Report

Generated: 2026-12-21 19:34

## Dataset Overview

- Raw records: 2168
- Clean records: 2153
- Date coverage: 1980-01-01 to 2024-12-01
- Regions: Central Europe, East Coast USA, North India, Southeast Asia
- Indicators: temperature, rainfall, humidity, co2, sea_level, wind_speed

## Data Quality

- Duplicates removed: 8
- Invalid records removed: 7
- Missing values filled: 72
- Parsed dates and sorted chronologically.
- Removed 8 duplicate rows.
- Removed 7 physically impossible records.
- Filled 72 missing values via per-region time interpolation.

## Summary Statistics

|             |   count |   mean |   std |    min |    25% |    50% |    75% |    max |
|:------------|--------:|-------:|------:|-------:|-------:|-------:|-------:|-------:|
| temperature |    2153 |  19.46 |  9.21 |  -0.65 |  12.79 |  20.55 |  27.14 |  36.29 |
| rainfall    |    2153 |  99.85 | 59.89 |   0    |  57.84 |  90.66 | 129.72 | 730.54 |
| humidity    |    2153 |  70.49 |  8.67 |  48.23 |  64.58 |  70.52 |  76.7  |  94.09 |
| co2         |    2153 | 389.78 | 31.81 | 336.85 | 361.83 | 387.57 | 416.59 | 450.06 |
| sea_level   |    2153 |  85.37 | 53.46 |  -3.14 |  39.04 |  82.09 | 130.21 | 188.22 |
| wind_speed  |    2153 |   3.5  |  0.91 |   0.83 |   2.87 |   3.48 |   4.13 |   6.07 |

## Key Findings

- Dataset covers 1980–2024 (2153 monthly records, 4 region(s)).
- Average temperature shows a warming trend: 18.98 °C (first 5 years) → 19.86 °C (last 5 years), a change of +0.88 °C.
- Hottest recorded month: 36.3 °C (Southeast Asia, 1998-06). Coldest: -0.7 °C (Central Europe, 1990-02).
- Wettest year: 1992 (5398 mm total across regions); driest year: 1990 (4316 mm).
- CO₂ concentration rose from 339.8 ppm (1980) to 447.1 ppm (2024), an increase of 107.3 ppm.
- Sea level rose by 180.6 mm over the study period (relative to the 1980 baseline).
- Temperature and CO₂ are correlated (r = 0.06). This association alone does not prove causation.
- Rainfall and humidity are correlated (r = 0.61), consistent with wetter months tending to be more humid.

## Trend Analysis (Mann-Kendall + Linear Trend)

| Indicator | Region | Slope/year | R² | MK tau | p-value | Direction |
|---|---|---|---|---|---|---|
| temperature | All regions (per-region average) | 0.0260 | 0.004 | 0.048 | 0.1177 | increasing |
| rainfall | All regions (per-region average) | 0.1523 | 0.002 | 0.031 | 0.2915 | increasing |
| co2 | All regions (per-region average) | 2.4501 | 0.995 | 0.975 | 0.0000 | increasing |
| sea_level | All regions (per-region average) | 4.1199 | 0.996 | 0.984 | 0.0000 | increasing |

## Detected Anomalies

Total anomalies detected: 87

| date                | region         | indicator   |   observed_value |   expected_value |   deviation |   z_score | severity   | method                   |
|:--------------------|:---------------|:------------|-----------------:|-----------------:|------------:|----------:|:-----------|:-------------------------|
| 1980-09-01 00:00:00 | Central Europe | temperature |         13.4208  |         18.5469  |    -5.12614 |  -4.04736 | High       | Z-score (seasonal-aware) |
| 1980-11-01 00:00:00 | East Coast USA | temperature |         11.16    |         14.56    |    -3.39999 |  -2.57006 | Moderate   | Z-score (seasonal-aware) |
| 1982-04-01 00:00:00 | Central Europe | temperature |          3.57    |          6.45467 |    -2.88467 |  -2.2776  | Moderate   | Z-score (seasonal-aware) |
| 1982-11-01 00:00:00 | Southeast Asia | temperature |         23.39    |         26.4527  |    -3.06267 |  -2.39095 | Moderate   | Z-score (seasonal-aware) |
| 1983-09-01 00:00:00 | Central Europe | temperature |         15.97    |         18.5469  |    -2.57691 |  -2.0346  | Moderate   | Z-score (seasonal-aware) |
| 1984-02-01 00:00:00 | North India    | temperature |         14.85    |         17.2967  |    -2.44667 |  -2.0877  | Moderate   | Z-score (seasonal-aware) |
| 1985-02-01 00:00:00 | North India    | temperature |         14.63    |         17.2967  |    -2.66667 |  -2.27542 | Moderate   | Z-score (seasonal-aware) |
| 1985-08-01 00:00:00 | Southeast Asia | temperature |         27.06    |         30.7152  |    -3.65522 |  -2.85355 | Moderate   | Z-score (seasonal-aware) |
| 1986-07-01 00:00:00 | North India    | temperature |         29.45    |         32.4304  |    -2.98044 |  -2.54316 | Moderate   | Z-score (seasonal-aware) |
| 1987-03-01 00:00:00 | East Coast USA | temperature |          2.21    |          5.06067 |    -2.85067 |  -2.15482 | Moderate   | Z-score (seasonal-aware) |
| 1987-03-01 00:00:00 | North India    | temperature |         22.86    |         20.2064  |     2.65356 |   2.26423 | Moderate   | Z-score (seasonal-aware) |
| 1987-07-01 00:00:00 | East Coast USA | temperature |         20.39    |         24.3911  |    -4.00109 |  -3.02443 | High       | Z-score (seasonal-aware) |
| 1987-08-01 00:00:00 | North India    | temperature |         29       |         31.4133  |    -2.41333 |  -2.05925 | Moderate   | Z-score (seasonal-aware) |
| 1987-08-01 00:00:00 | East Coast USA | temperature |         22.03    |         25.1813  |    -3.15133 |  -2.3821  | Moderate   | Z-score (seasonal-aware) |
| 1989-02-01 00:00:00 | Southeast Asia | temperature |         22.89    |         25.5354  |    -2.64544 |  -2.06524 | Moderate   | Z-score (seasonal-aware) |
| 1989-04-01 00:00:00 | North India    | temperature |         29.5618  |         24.6718  |     4.88996 |   4.17252 | High       | Z-score (seasonal-aware) |
| 1991-03-01 00:00:00 | North India    | temperature |         17.33    |         20.2064  |    -2.87644 |  -2.45442 | Moderate   | Z-score (seasonal-aware) |
| 1991-06-01 00:00:00 | North India    | temperature |         28.7     |         31.494   |    -2.794   |  -2.38407 | Moderate   | Z-score (seasonal-aware) |
| 1991-11-01 00:00:00 | East Coast USA | temperature |         11.6     |         14.56    |    -2.95999 |  -2.23746 | Moderate   | Z-score (seasonal-aware) |
| 1993-05-01 00:00:00 | Southeast Asia | temperature |         26.4     |         29.5351  |    -3.13511 |  -2.44751 | Moderate   | Z-score (seasonal-aware) |
| 1994-04-01 00:00:00 | Southeast Asia | temperature |         25.22    |         27.8831  |    -2.66311 |  -2.07903 | Moderate   | Z-score (seasonal-aware) |
| 1994-12-01 00:00:00 | Central Europe | temperature |         10.3404  |          6.75452 |     3.58587 |   2.83123 | Moderate   | Z-score (seasonal-aware) |
| 1995-05-01 00:00:00 | East Coast USA | temperature |         11.62    |         14.3256  |    -2.70558 |  -2.04516 | Moderate   | Z-score (seasonal-aware) |
| 1996-11-01 00:00:00 | North India    | temperature |         18.15    |         20.6398  |    -2.48978 |  -2.12448 | Moderate   | Z-score (seasonal-aware) |
| 1998-01-01 00:00:00 | East Coast USA | temperature |          7.68    |          4.93067 |     2.74933 |   2.07823 | Moderate   | Z-score (seasonal-aware) |
| 1998-06-01 00:00:00 | North India    | temperature |         29.04    |         31.494   |    -2.454   |  -2.09396 | Moderate   | Z-score (seasonal-aware) |
| 1998-06-01 00:00:00 | Southeast Asia | temperature |         36.2937  |         30.8199  |     5.47381 |   4.27328 | High       | Z-score (seasonal-aware) |
| 1998-11-01 00:00:00 | Central Europe | temperature |          7.95    |         11.0959  |    -3.14593 |  -2.48387 | Moderate   | Z-score (seasonal-aware) |
| 1999-01-01 00:00:00 | North India    | temperature |         13.36    |         16.5382  |    -3.17822 |  -2.71192 | Moderate   | Z-score (seasonal-aware) |
| 1999-06-01 00:00:00 | Southeast Asia | temperature |         33.4     |         30.8199  |     2.58014 |   2.01426 | Moderate   | Z-score (seasonal-aware) |
| 2000-07-01 00:00:00 | Central Europe | temperature |         15.36    |         18.7911  |    -3.43114 |  -2.70906 | Moderate   | Z-score (seasonal-aware) |
| 2001-04-01 00:00:00 | East Coast USA | temperature |          5.94    |          8.79956 |    -2.85956 |  -2.16154 | Moderate   | Z-score (seasonal-aware) |
| 2001-06-01 00:00:00 | East Coast USA | temperature |         15.225   |         19.6016  |    -4.37656 |  -3.30825 | High       | Z-score (seasonal-aware) |
| 2001-07-01 00:00:00 | North India    | temperature |         35.45    |         32.4304  |     3.01956 |   2.57653 | Moderate   | Z-score (seasonal-aware) |
| 2001-10-01 00:00:00 | Central Europe | temperature |          9.24867 |         15.311   |    -6.0623  |  -4.78651 | High       | Z-score (seasonal-aware) |
| 2001-11-01 00:00:00 | Southeast Asia | temperature |         29.81    |         26.4527  |     3.35733 |   2.62099 | Moderate   | Z-score (seasonal-aware) |
| 2002-02-01 00:00:00 | North India    | temperature |         20.1     |         17.2967  |     2.80333 |   2.39204 | Moderate   | Z-score (seasonal-aware) |
| 2002-08-01 00:00:00 | East Coast USA | temperature |         27.83    |         25.1813  |     2.64867 |   2.00213 | Moderate   | Z-score (seasonal-aware) |
| 2002-12-01 00:00:00 | Southeast Asia | temperature |         22.02    |         25.3753  |    -3.35533 |  -2.61943 | Moderate   | Z-score (seasonal-aware) |
| 2003-01-01 00:00:00 | Southeast Asia | temperature |         27.67    |         24.7203  |     2.94968 |   2.30275 | Moderate   | Z-score (seasonal-aware) |
| 2004-09-01 00:00:00 | Central Europe | temperature |         15.74    |         18.5469  |    -2.80691 |  -2.2162  | Moderate   | Z-score (seasonal-aware) |
| 2004-11-01 00:00:00 | Central Europe | temperature |         14.05    |         11.0959  |     2.95407 |   2.3324  | Moderate   | Z-score (seasonal-aware) |
| 2005-02-01 00:00:00 | North India    | temperature |         14.47    |         17.2967  |    -2.82667 |  -2.41195 | Moderate   | Z-score (seasonal-aware) |
| 2006-05-01 00:00:00 | Central Europe | temperature |          7.62    |         10.9846  |    -3.36456 |  -2.65649 | Moderate   | Z-score (seasonal-aware) |
| 2006-12-01 00:00:00 | Central Europe | temperature |         11.9983  |          6.75452 |     5.24378 |   4.14024 | High       | Z-score (seasonal-aware) |
| 2007-03-01 00:00:00 | Southeast Asia | temperature |         18.7951  |         26.3344  |    -7.53934 |  -5.88579 | High       | Z-score (seasonal-aware) |
| 2007-08-01 00:00:00 | North India    | temperature |         33.99    |         31.4133  |     2.57667 |   2.19862 | Moderate   | Z-score (seasonal-aware) |
| 2008-01-01 00:00:00 | North India    | temperature |         19.07    |         16.5382  |     2.53178 |   2.16032 | Moderate   | Z-score (seasonal-aware) |
| 2008-01-01 00:00:00 | Central Europe | temperature |          6.75813 |          3.42251 |     3.33561 |   2.63364 | Moderate   | Z-score (seasonal-aware) |
| 2008-03-01 00:00:00 | Southeast Asia | temperature |         28.97    |         26.3344  |     2.63557 |   2.05753 | Moderate   | Z-score (seasonal-aware) |

## Forecast Summary

- Indicator: temperature
- Region: Central Europe
- Method: Linear Regression
- MAE (test): 5.665
- RMSE (test): 6.370
- Test observations: 107

Forecasted values are statistical extrapolations, not physical climate projections, and carry no guaranteed accuracy.

---

**Note:** Correlation does not imply causation. Synthetic demonstration records are labelled `synthetic_simulation` and are not real observations.

Developed by Mohammad Tashfeen