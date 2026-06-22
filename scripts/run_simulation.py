from carbon_aware_scheduler.config import settings
from carbon_aware_scheduler.data.load_data import load_carbon_intensity, load_jobs
from carbon_aware_scheduler.simulation.simulate_workloads import run_simulation

if __name__ == "__main__":
    jobs = load_jobs(settings.raw_data_dir / "synthetic_jobs.csv")
    forecast = load_carbon_intensity(
        settings.raw_data_dir / "synthetic_carbon_intensity.csv", settings.region
    )
    _, comparison = run_simulation(
        jobs,
        forecast,
        settings.compute_capacity,
        settings.processed_data_dir / "scheduled_jobs.csv",
        settings.figures_dir,
    )
    print(comparison.to_string(index=False))
