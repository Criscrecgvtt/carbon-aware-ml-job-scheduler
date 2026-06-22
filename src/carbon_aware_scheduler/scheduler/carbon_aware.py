"""Carbon-aware scheduling strategy."""

import pandas as pd

from .baseline import PRIORITY_WEIGHT
from .optimizer import schedule_jobs, window_average_intensity


def _carbon_score(job, start, forecast):
    earliest = pd.Timestamp(job["earliest_start_time"]).ceil("h")
    delay = max(0.0, (start - earliest).total_seconds() / 3600)
    if not bool(job["flexible"]):
        return delay * 1_000_000
    intensity = window_average_intensity(start, float(job["estimated_duration_hours"]), forecast)
    penalty = {"high": 18.0, "medium": 4.0, "low": 1.0}.get(str(job["priority"]), 1.0)
    excessive = 100_000 if job["priority"] == "high" and delay > 6 else 0
    return intensity + penalty * delay + excessive


def schedule_carbon_aware(jobs, carbon_forecast, compute_capacity=1):
    ranked = jobs.assign(
        _fixed=(~jobs["flexible"].astype(bool)).astype(int),
        _priority=jobs["priority"].map(PRIORITY_WEIGHT).fillna(1),
    ).sort_values(
        ["_fixed", "_priority", "deadline", "earliest_start_time"],
        ascending=[False, False, True, True],
    )
    return schedule_jobs(jobs, carbon_forecast, compute_capacity, list(ranked.index), _carbon_score)
