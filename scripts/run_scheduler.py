from carbon_aware_scheduler.config import settings
from carbon_aware_scheduler.data.load_data import load_carbon_intensity, load_jobs
from carbon_aware_scheduler.metrics.evaluation import evaluate_schedule
from carbon_aware_scheduler.scheduler import schedule_carbon_aware

if __name__ == "__main__":
    jobs = load_jobs(settings.raw_data_dir / "synthetic_jobs.csv")
    forecast = load_carbon_intensity(
        settings.raw_data_dir / "synthetic_carbon_intensity.csv", settings.region
    )
    result = schedule_carbon_aware(jobs, forecast, settings.compute_capacity)
    settings.processed_data_dir.mkdir(parents=True, exist_ok=True)
    result.to_csv(settings.processed_data_dir / "scheduled_jobs.csv", index=False)
    print(evaluate_schedule(result, forecast, settings.compute_capacity))
