"""
Synthetic climate dataset generator (virtual simulation).

Creates a realistic monthly climate dataset for demonstration purposes.
The data is SYNTHETIC and must never be presented as real observations.

Design:
- 4 regions, monthly frequency, 1980-2024 (45 years).
- Temperature: seasonal cycle + long-term warming trend + noise + anomalies.
- Rainfall: seasonal cycle + noise + controlled extremes.
- Humidity: seasonal cycle, correlated with temperature/rainfall.
- CO2: steadily rising trend (ppm), shared across regions with small offsets.
- Sea level: slowly rising trend (mm relative to 1980 baseline).
- Wind speed: seasonal + noise.

A small number of missing values, duplicate rows and invalid entries are
injected deliberately so the preprocessing pipeline can be demonstrated.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

RANDOM_SEED = 42

# Region profiles: (region, country, base_temp, seasonal_amplitude,
#                   rainfall_base, humidity_base, phase_shift_months)
REGIONS = [
    ("North India", "India", 24.0, 8.0, 95.0, 62.0, 0),
    ("Central Europe", "Germany", 10.5, 9.0, 70.0, 74.0, 1),
    ("East Coast USA", "United States", 14.0, 11.0, 85.0, 68.0, 1),
    ("Southeast Asia", "Thailand", 27.5, 3.0, 150.0, 78.0, 0),
]

START_YEAR = 1980
END_YEAR = 2024


def generate_synthetic_climate_data(seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Generate the synthetic monthly climate dataset."""
    rng = np.random.default_rng(seed)
    dates = pd.date_range(f"{START_YEAR}-01-01", f"{END_YEAR}-12-01", freq="MS")
    n = len(dates)
    years = dates.year.to_numpy()
    months = dates.month.to_numpy()
    # Fractional year for smooth trends (0.0 at Jan 1980)
    t_years = (years - START_YEAR) + (months - 1) / 12.0

    # Shared global signals -------------------------------------------------
    # CO2: ~339 ppm in 1980 rising to ~425 ppm in 2024 (realistic shape)
    co2_base = 339.0 + 1.9 * t_years + 0.012 * t_years**2
    co2_base += 1.6 * np.sin(2 * np.pi * (months - 5) / 12.0)  # seasonal cycle
    co2_base += rng.normal(0, 0.35, n)

    # Sea level: 0 mm in 1980 rising ~3.4 mm/year, accelerating slightly
    sea_level_base = 3.2 * t_years + 0.02 * t_years**2
    sea_level_base += rng.normal(0, 1.2, n)

    frames: list[pd.DataFrame] = []
    for region, country, base_temp, amp, rain_base, hum_base, phase in REGIONS:
        # Temperature: seasonal + warming trend (+0.022 C/year) + noise
        seasonal = amp * np.sin(2 * np.pi * (months - 4 - phase) / 12.0)
        warming = 0.022 * t_years
        temp = base_temp + seasonal + warming + rng.normal(0, 1.1, n)

        # Rainfall: seasonal (monsoon-like peak) + noise, clipped at 0
        rain_seasonal = 1.0 + 0.55 * np.sin(2 * np.pi * (months - 6 - phase) / 12.0)
        rainfall = rain_base * rain_seasonal + rng.normal(0, rain_base * 0.28, n)
        rainfall = np.clip(rainfall, 0, None)

        # Humidity: seasonal, partly tied to rainfall
        humidity = (
            hum_base
            + 6.0 * np.sin(2 * np.pi * (months - 7 - phase) / 12.0)
            + 0.04 * (rainfall - rain_base)
            + rng.normal(0, 2.5, n)
        )
        humidity = np.clip(humidity, 15, 100)

        # Wind speed: seasonal + noise
        wind = 3.5 + 0.8 * np.sin(2 * np.pi * (months - 3 - phase) / 12.0) + rng.normal(0, 0.7, n)
        wind = np.clip(wind, 0.2, None)

        # CO2 / sea level with small regional offsets
        co2 = co2_base + rng.normal(0, 0.4, n)
        sea = sea_level_base + rng.normal(0, 0.8, n)

        df = pd.DataFrame(
            {
                "date": dates,
                "year": years,
                "month": months,
                "region": region,
                "country": country,
                "temperature": np.round(temp, 2),
                "rainfall": np.round(rainfall, 2),
                "humidity": np.round(humidity, 2),
                "co2": np.round(co2, 2),
                "sea_level": np.round(sea, 2),
                "wind_speed": np.round(wind, 2),
                "data_source": "synthetic_simulation",
            }
        )
        frames.append(df)

    data = pd.concat(frames, ignore_index=True)

    # ---- Inject controlled anomalies (realistic extremes) ------------------
    # Heatwave months: +4 to +6 C above expected
    heat_idx = rng.choice(data.index, size=10, replace=False)
    data.loc[heat_idx, "temperature"] += rng.uniform(4.0, 6.0, size=len(heat_idx))

    # Extreme rainfall months: 2.5x-3.5x
    rain_idx = rng.choice(data.index, size=10, replace=False)
    data.loc[rain_idx, "rainfall"] *= rng.uniform(2.5, 3.5, size=len(rain_idx))

    # Drought months: near-zero rainfall
    drought_idx = rng.choice(data.index, size=6, replace=False)
    data.loc[drought_idx, "rainfall"] = rng.uniform(0, 3, size=len(drought_idx))

    # Cold snap months: -5 to -8 C
    cold_idx = rng.choice(data.index, size=6, replace=False)
    data.loc[cold_idx, "temperature"] -= rng.uniform(5.0, 8.0, size=len(cold_idx))

    # ---- Inject data-quality issues for the cleaning demo ------------------
    # Missing values (~1.5% scattered)
    for col in ["temperature", "rainfall", "humidity", "wind_speed"]:
        miss_idx = rng.choice(data.index, size=18, replace=False)
        data.loc[miss_idx, col] = np.nan

    # A few invalid entries (physically impossible) to be flagged/removed
    bad_temp = rng.choice(data.index, size=4, replace=False)
    data.loc[bad_temp, "temperature"] = [95.0, -85.0, 120.0, -75.0]
    bad_hum = rng.choice(data.index, size=3, replace=False)
    data.loc[bad_hum, "humidity"] = [150.0, -20.0, 130.0]

    # Duplicate rows (exact copies)
    dupes = data.sample(n=8, random_state=seed)
    data = pd.concat([data, dupes], ignore_index=True)

    data = data.sort_values(["region", "date"]).reset_index(drop=True)
    return data


def save_synthetic_dataset(path: str, seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Generate and save the synthetic dataset to CSV."""
    data = generate_synthetic_climate_data(seed=seed)
    data.to_csv(path, index=False)
    return data


if __name__ == "__main__":
    import sys

    out = sys.argv[1] if len(sys.argv) > 1 else "data/raw/climate_data.csv"
    df = save_synthetic_dataset(out)
    print(f"Saved {len(df)} rows to {out}")
    print(df.head())
