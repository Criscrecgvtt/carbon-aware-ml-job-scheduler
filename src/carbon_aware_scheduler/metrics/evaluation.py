"""Operational and environmental schedule evaluation."""

import math

import pandas as pd

from .carbon import add_emissions

WEIGHTS = {"high": 3, "medium": 2, "low": 1}


def evaluate_schedule(schedule, forecast, compute_capacity, baseline_emissions_kg=None):
    enriched = add_emissions(schedule, forecast)
    scheduled = enriched.loc[enriched["status"] == "scheduled"].copy()
    missed = int((enriched["status"] != "scheduled").sum())
    if scheduled.empty:
        average_delay = weighted_delay = average_intensity = 0.0
    else:
        scheduled["delay"] = (
            pd.to_datetime(scheduled["scheduled_start_time"])
            - pd.to_datetime(scheduled["earliest_start_time"])
        ).dt.total_seconds() / 3600
        scheduled["weight"] = scheduled["priority"].map(WEIGHTS).fillna(1)
        average_delay = float(scheduled["delay"].mean())
        weighted_delay = float(
            (scheduled["delay"] * scheduled["weight"]).sum() / scheduled["weight"].sum()
        )
        average_intensity = float(scheduled["average_carbon_intensity_gco2_per_kwh"].mean())
    total = float(enriched["estimated_emissions_kgco2e"].sum())
    used = sum(math.ceil(float(v)) for v in scheduled["estimated_duration_hours"])
    utilization = used / (max(1, forecast["timestamp"].nunique()) * compute_capacity)
    reduction = (
        None
        if not baseline_emissions_kg
        else 100 * (baseline_emissions_kg - total) / baseline_emissions_kg
    )
    return {
        "total_estimated_emissions_kgco2e": round(total, 3),
        "average_carbon_intensity_gco2_per_kwh": round(average_intensity, 2),
        "missed_deadlines": missed,
        "average_delay_hours": round(average_delay, 2),
        "priority_weighted_delay_hours": round(weighted_delay, 2),
        "compute_utilization_percent": round(utilization * 100, 2),
        "carbon_reduction_vs_baseline_percent": None if reduction is None else round(reduction, 2),
    }
