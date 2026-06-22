"""Small, explainable greedy optimization engine."""

from collections import Counter
from collections.abc import Callable

import pandas as pd

from .constraints import candidate_start_times, has_capacity, required_slots, reserve_capacity

StartScorer = Callable[[pd.Series, pd.Timestamp, pd.DataFrame], float]


def window_average_intensity(start, duration_hours: float, forecast: pd.DataFrame) -> float:
    slots = required_slots(duration_hours)
    end = start + pd.Timedelta(hours=slots)
    values = forecast.loc[
        (forecast["timestamp"] >= start) & (forecast["timestamp"] < end),
        "carbon_intensity_gco2_per_kwh",
    ]
    return float(values.mean()) if len(values) == slots else float("inf")


def schedule_jobs(jobs, carbon_forecast, compute_capacity, job_order, score_start):
    if compute_capacity < 1:
        raise ValueError("compute_capacity must be at least 1")
    forecast = carbon_forecast.sort_values("timestamp").drop_duplicates("timestamp")
    forecast_times = forecast["timestamp"].map(pd.Timestamp)
    occupancy, results = Counter(), []
    for index in job_order:
        job = jobs.loc[index]
        duration = float(job["estimated_duration_hours"])
        feasible = [
            s
            for s in candidate_start_times(job, forecast_times)
            if has_capacity(s, duration, occupancy, compute_capacity)
        ]
        result = job.to_dict()
        if not feasible:
            result.update(
                scheduled_start_time=pd.NaT,
                scheduled_end_time=pd.NaT,
                status="unscheduled",
                scheduling_score=None,
            )
        else:
            start = min(feasible, key=lambda s: (score_start(job, s, forecast), s))
            reserve_capacity(start, duration, occupancy)
            result.update(
                scheduled_start_time=start,
                scheduled_end_time=start + pd.Timedelta(hours=required_slots(duration)),
                status="scheduled",
                scheduling_score=round(float(score_start(job, start, forecast)), 4),
            )
        results.append(result)
    return pd.DataFrame(results).sort_values("job_id").reset_index(drop=True)
