"""Constraint helpers shared by scheduling strategies."""

import math
from collections import Counter

import pandas as pd


def required_slots(duration_hours: float) -> int:
    if duration_hours <= 0:
        raise ValueError("estimated_duration_hours must be positive")
    return math.ceil(duration_hours)


def slot_range(start: pd.Timestamp, duration_hours: float) -> list[pd.Timestamp]:
    return list(pd.date_range(start=start, periods=required_slots(duration_hours), freq="h"))


def candidate_start_times(job: pd.Series, forecast_times: pd.Series) -> list[pd.Timestamp]:
    duration = pd.Timedelta(hours=required_slots(float(job["estimated_duration_hours"])))
    earliest = pd.Timestamp(job["earliest_start_time"]).ceil("h")
    latest = pd.Timestamp(job["deadline"]) - duration
    return [pd.Timestamp(t) for t in forecast_times if earliest <= pd.Timestamp(t) <= latest]


def has_capacity(start, duration_hours, occupancy, compute_capacity: int) -> bool:
    if compute_capacity < 1:
        raise ValueError("compute_capacity must be at least 1")
    return all(occupancy[slot] < compute_capacity for slot in slot_range(start, duration_hours))


def reserve_capacity(start, duration_hours, occupancy) -> None:
    occupancy.update(slot_range(start, duration_hours))


def schedule_is_valid(schedule: pd.DataFrame, compute_capacity: int) -> bool:
    occupancy = Counter()
    for _, row in schedule.loc[schedule["status"] == "scheduled"].iterrows():
        start = pd.Timestamp(row["scheduled_start_time"])
        end = pd.Timestamp(row["scheduled_end_time"])
        if start < pd.Timestamp(row["earliest_start_time"]) or end > pd.Timestamp(row["deadline"]):
            return False
        reserve_capacity(start, float(row["estimated_duration_hours"]), occupancy)
    return not occupancy or max(occupancy.values()) <= compute_capacity
