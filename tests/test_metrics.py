import pytest

from carbon_aware_scheduler.metrics.carbon import total_emissions_kg
from carbon_aware_scheduler.scheduler import schedule_as_soon_as_possible


def test_emissions_math(jobs, forecast):
    result = schedule_as_soon_as_possible(jobs.iloc[[0]], forecast, 1)
    assert total_emissions_kg(result, forecast) == pytest.approx(2 * 2 * 390 / 1000)
