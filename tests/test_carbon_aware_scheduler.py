from carbon_aware_scheduler.metrics.carbon import total_emissions_kg
from carbon_aware_scheduler.scheduler import schedule_as_soon_as_possible, schedule_carbon_aware


def test_carbon_aware_reduces_emissions(jobs, forecast):
    job = jobs.iloc[[0]]
    assert total_emissions_kg(
        schedule_carbon_aware(job, forecast, 1), forecast
    ) < total_emissions_kg(schedule_as_soon_as_possible(job, forecast, 1), forecast)


def test_fixed_job_runs_asap(jobs, forecast):
    result = schedule_carbon_aware(jobs.iloc[[1]], forecast, 1)
    assert result.loc[0, "scheduled_start_time"] == jobs.iloc[1]["earliest_start_time"]
