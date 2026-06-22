from carbon_aware_scheduler.data.generate_synthetic_data import (
    generate_carbon_intensity,
    generate_jobs,
)


def test_generated_data_shape_and_columns():
    jobs, carbon = (
        generate_jobs(hours=48, n_jobs=10, seed=7),
        generate_carbon_intensity(hours=48, seed=7),
    )
    assert len(jobs) == 10 and len(carbon) == 96
    assert {"job_id", "deadline", "priority", "flexible"} <= set(jobs)
    assert {"timestamp", "region", "carbon_intensity_gco2_per_kwh"} <= set(carbon)
