from carbon_aware_scheduler.scheduler import schedule_as_soon_as_possible
from carbon_aware_scheduler.scheduler.constraints import schedule_is_valid


def test_deadlines_and_capacity(jobs, forecast):
    assert schedule_is_valid(schedule_as_soon_as_possible(jobs, forecast, 1), 1)
