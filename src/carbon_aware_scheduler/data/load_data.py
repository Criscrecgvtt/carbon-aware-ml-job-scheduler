"""Validated CSV loading helpers."""

from pathlib import Path

import pandas as pd


def load_jobs(path: Path | str) -> pd.DataFrame:
    """Load jobs and parse timestamp fields."""
    return pd.read_csv(
        path,
        parse_dates=["earliest_start_time", "deadline", "created_at"],
    )


def load_carbon_intensity(path: Path | str, region: str | None = None) -> pd.DataFrame:
    """Load a carbon forecast and optionally select one region."""
    data = pd.read_csv(path, parse_dates=["timestamp"])
    if region is not None:
        data = data.loc[data["region"] == region].copy()
    return data.sort_values("timestamp").reset_index(drop=True)
