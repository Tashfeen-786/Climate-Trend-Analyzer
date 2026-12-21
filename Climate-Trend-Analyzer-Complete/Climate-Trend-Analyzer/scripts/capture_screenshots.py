"""
Automated screenshot capture for the Climate Trend Analyzer Streamlit app.

Usage:
    1. Start the app:  streamlit run app/app.py --server.port 8501
    2. Run this script: python scripts/capture_screenshots.py

Captures genuine full-page screenshots of every app page into
images/screenshots/ using Playwright (headless Chromium).
"""

from __future__ import annotations

import os
import sys
import time

from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE, "images", "screenshots")
APP_URL = os.environ.get("APP_URL", "http://localhost:8501")

# (sidebar page label, screenshot filename)
PAGES = [
    ("Overview Dashboard", "dashboard_overview.png"),
    ("Dataset Management", "dataset_preview.png"),
    ("Temperature Analysis", "temperature_trend.png"),
    ("Rainfall Analysis", "rainfall_analysis.png"),
    ("Seasonal Analysis", "seasonal_patterns.png"),
    ("Climate Correlation", "correlation_analysis.png"),
    ("Anomaly Detection", "anomaly_detection.png"),
    ("Climate Forecasting", "climate_forecast.png"),
    ("Regional Comparison", "regional_comparison.png"),
    ("Reports and Insights", "climate_insights.png"),
    ("Project Information", "project_information.png"),
]


def wait_for_app(page) -> None:
    """Wait until the Streamlit app has rendered its main content."""
    page.wait_for_selector("text=Climate Trend Analyzer", timeout=120_000)
    # Wait for the data-loading spinner to disappear
    try:
        page.wait_for_selector("text=Loading climate data", state="detached", timeout=60_000)
    except Exception:
        pass
    page.wait_for_timeout(4000)


def goto_page(page, label: str) -> None:
    """Click a sidebar navigation option and wait for the page to render."""
    page.click(f"text={label}", timeout=30_000)
    page.wait_for_timeout(6000)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1600, "height": 1000})
        page.goto(APP_URL, wait_until="networkidle", timeout=120_000)
        wait_for_app(page)

        for label, filename in PAGES:
            if label != "Overview Dashboard":
                goto_page(page, label)
            page.screenshot(path=os.path.join(OUT_DIR, filename), full_page=True)
            print(f"Captured {filename}")

        # Extra detail shots on pages with multiple required captures
        goto_page(page, "Dataset Management")
        page.screenshot(path=os.path.join(OUT_DIR, "data_quality_report.png"), full_page=True)
        print("Captured data_quality_report.png")

        goto_page(page, "Seasonal Analysis")
        page.screenshot(path=os.path.join(OUT_DIR, "climate_heatmap.png"), full_page=True)
        print("Captured climate_heatmap.png")

        goto_page(page, "Anomaly Detection")
        page.screenshot(path=os.path.join(OUT_DIR, "anomaly_results.png"), full_page=True)
        print("Captured anomaly_results.png")

        goto_page(page, "Climate Forecasting")
        page.screenshot(path=os.path.join(OUT_DIR, "actual_vs_predicted.png"), full_page=True)
        print("Captured actual_vs_predicted.png")

        browser.close()
    print("All screenshots captured.")


if __name__ == "__main__":
    main()
