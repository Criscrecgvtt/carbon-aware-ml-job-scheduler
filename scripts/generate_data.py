from carbon_aware_scheduler.config import settings
from carbon_aware_scheduler.data.generate_synthetic_data import write_synthetic_data

if __name__ == "__main__":
    jobs, carbon = write_synthetic_data(settings.raw_data_dir, settings.random_seed)
    print(f"Wrote {jobs}\nWrote {carbon}")
