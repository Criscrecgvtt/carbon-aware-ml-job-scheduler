import pandas as pd

from carbon_aware_scheduler.scheduler import schedule_by_priority


def test_high_priority_job_claims_limited_capacity_first(forecast):
    common = {
        "job_type": "training",
        "estimated_duration_hours": 2,
        "earliest_start_time": pd.Timestamp("2026-01-01 00:00"),
        "deadline": pd.Timestamp("2026-01-01 04:00"),
        "estimated_power_kw": 1.0,
        "flexible": True,
        "owner_team": "test",
        "created_at": pd.Timestamp("2025-12-31 22:00"),
    }
    jobs = pd.DataFrame(
        [
            {**common, "job_id": "low", "priority": "low"},
            {**common, "job_id": "high", "priority": "high"},
        ]
    )

    result = schedule_by_priority(jobs, forecast, compute_capacity=1).set_index("job_id")

    assert result.loc["high", "scheduled_start_time"] == pd.Timestamp("2026-01-01 00:00")
    assert result.loc["low", "scheduled_start_time"] == pd.Timestamp("2026-01-01 02:00")
