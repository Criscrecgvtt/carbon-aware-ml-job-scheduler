import pandas as pd

from carbon_aware_scheduler.scheduler import schedule_as_soon_as_possible


def test_baseline_starts_asap(jobs, forecast):
    result = schedule_as_soon_as_possible(jobs.iloc[[0]], forecast, 1)
    assert result.loc[0, "scheduled_start_time"] == pd.Timestamp("2026-01-01 00:00")
