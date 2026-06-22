"""Generate reproducible synthetic ML workloads and grid forecasts."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

JOB_TYPES = ("training", "evaluation", "batch_inference", "feature_extraction")
TEAMS = ("search", "recommendations", "platform", "trust_safety")
REGIONS = ("eu-west-synthetic", "eu-north-synthetic")


def generate_carbon_intensity(
    start: str | pd.Timestamp = "2026-01-05 00:00:00",
    hours: int = 168,
    seed: int = 42,
    regions: tuple[str, ...] = REGIONS,
) -> pd.DataFrame:
    """Create hourly carbon forecasts with solar dips, evening peaks, and noise."""
    rng = np.random.default_rng(seed)
    timestamps = pd.date_range(start=start, periods=hours, freq="h")
    records: list[dict[str, object]] = []
    for region_index, region in enumerate(regions):
        for timestamp in timestamps:
            hour = timestamp.hour
            solar_dip = 95 * np.exp(-((hour - 13) ** 2) / 15)
            evening_peak = 75 * np.exp(-((hour - 19) ** 2) / 8)
            regional_offset = -25 * region_index
            intensity = np.clip(
                300 - solar_dip + evening_peak + regional_offset + rng.normal(0, 13),
                90,
                520,
            )
            renewable_share = np.clip(0.72 - intensity / 650 + rng.normal(0, 0.025), 0.1, 0.9)
            if 17 <= hour <= 21:
                load = "high"
            elif 0 <= hour <= 6:
                load = "low"
            else:
                load = "medium"
            records.append(
                {
                    "timestamp": timestamp,
                    "region": region,
                    "carbon_intensity_gco2_per_kwh": round(float(intensity), 2),
                    "renewable_share": round(float(renewable_share), 3),
                    "grid_load_level": load,
                }
            )
    return pd.DataFrame(records)


def generate_jobs(
    start: str | pd.Timestamp = "2026-01-05 00:00:00",
    hours: int = 168,
    n_jobs: int = 40,
    seed: int = 42,
) -> pd.DataFrame:
    """Create feasible synthetic jobs with realistic flexibility and power ranges."""
    rng = np.random.default_rng(seed)
    start = pd.Timestamp(start)
    records: list[dict[str, object]] = []
    duration_ranges = {
        "training": (3, 9, 2.8, 6.0),
        "evaluation": (1, 4, 0.8, 2.0),
        "batch_inference": (1, 5, 1.2, 3.0),
        "feature_extraction": (2, 6, 1.5, 3.5),
    }
    priorities = np.array(["low", "medium", "high"])
    for index in range(n_jobs):
        job_type = str(rng.choice(JOB_TYPES, p=[0.3, 0.2, 0.3, 0.2]))
        min_duration, max_duration, min_power, max_power = duration_ranges[job_type]
        duration = int(rng.integers(min_duration, max_duration + 1))
        max_release = max(1, hours - duration - 14)
        earliest = start + pd.Timedelta(hours=int(rng.integers(0, max_release)))
        slack = int(rng.integers(duration + 3, min(duration + 30, hours) + 1))
        deadline = min(earliest + pd.Timedelta(hours=slack), start + pd.Timedelta(hours=hours))
        priority = str(rng.choice(priorities, p=[0.3, 0.45, 0.25]))
        records.append(
            {
                "job_id": f"job-{index + 1:03d}",
                "job_type": job_type,
                "estimated_duration_hours": duration,
                "earliest_start_time": earliest,
                "deadline": deadline,
                "priority": priority,
                "estimated_power_kw": round(float(rng.uniform(min_power, max_power)), 2),
                "flexible": bool(rng.random() < 0.8),
                "owner_team": str(rng.choice(TEAMS)),
                "created_at": earliest - pd.Timedelta(hours=int(rng.integers(1, 13))),
            }
        )
    return pd.DataFrame(records).sort_values("earliest_start_time").reset_index(drop=True)


def write_synthetic_data(output_dir: Path, seed: int = 42) -> tuple[Path, Path]:
    """Generate and write both project datasets."""
    output_dir.mkdir(parents=True, exist_ok=True)
    jobs_path = output_dir / "synthetic_jobs.csv"
    carbon_path = output_dir / "synthetic_carbon_intensity.csv"
    generate_jobs(seed=seed).to_csv(jobs_path, index=False)
    generate_carbon_intensity(seed=seed).to_csv(carbon_path, index=False)
    return jobs_path, carbon_path
