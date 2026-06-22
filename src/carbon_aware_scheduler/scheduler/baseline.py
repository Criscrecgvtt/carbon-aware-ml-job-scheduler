"""Baseline and priority-first strategies."""

from .optimizer import schedule_jobs

PRIORITY_WEIGHT = {"high": 3, "medium": 2, "low": 1}


def _earliest_score(job, start, forecast):
    del job, forecast
    return start.value / 1e18


def schedule_as_soon_as_possible(jobs, carbon_forecast, compute_capacity=1):
    order = list(jobs.sort_values(["earliest_start_time", "created_at", "job_id"]).index)
    return schedule_jobs(jobs, carbon_forecast, compute_capacity, order, _earliest_score)


def schedule_by_priority(jobs, carbon_forecast, compute_capacity=1):
    ranked = jobs.assign(_priority=jobs["priority"].map(PRIORITY_WEIGHT).fillna(1)).sort_values(
        ["_priority", "deadline", "earliest_start_time"], ascending=[False, True, True]
    )
    return schedule_jobs(
        jobs, carbon_forecast, compute_capacity, list(ranked.index), _earliest_score
    )
