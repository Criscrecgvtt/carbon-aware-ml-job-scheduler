from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from carbon_aware_scheduler.metrics.carbon import add_emissions
from carbon_aware_scheduler.metrics.evaluation import evaluate_schedule
from carbon_aware_scheduler.scheduler import (
    schedule_as_soon_as_possible,
    schedule_by_priority,
    schedule_carbon_aware,
)


def run_simulation(jobs, forecast, compute_capacity=2, output_csv=None, figures_dir=None):
    schedules = {
        "baseline": schedule_as_soon_as_possible(jobs, forecast, compute_capacity),
        "priority": schedule_by_priority(jobs, forecast, compute_capacity),
        "carbon_aware": schedule_carbon_aware(jobs, forecast, compute_capacity),
    }
    baseline_total = evaluate_schedule(schedules["baseline"], forecast, compute_capacity)[
        "total_estimated_emissions_kgco2e"
    ]
    comparison = pd.DataFrame(
        [
            {
                "scheduler": name,
                **evaluate_schedule(value, forecast, compute_capacity, float(baseline_total)),
            }
            for name, value in schedules.items()
        ]
    )
    if output_csv:
        Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
        add_emissions(schedules["carbon_aware"], forecast).to_csv(output_csv, index=False)
    if figures_dir:
        _figures(schedules, comparison, forecast, Path(figures_dir))
    return schedules, comparison


def _figures(schedules, comparison, forecast, output):
    output.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(10, 4))
    plt.plot(forecast["timestamp"], forecast["carbon_intensity_gco2_per_kwh"])
    plt.ylabel("gCO2e / kWh")
    plt.title("Synthetic hourly carbon intensity")
    plt.tight_layout()
    plt.savefig(output / "carbon_intensity_over_time.png", dpi=150)
    plt.close()
    for name in ("baseline", "carbon_aware"):
        rows = (
            schedules[name]
            .loc[schedules[name]["status"] == "scheduled"]
            .sort_values("scheduled_start_time")
        )
        left = (
            pd.to_datetime(rows["scheduled_start_time"]) - forecast["timestamp"].min()
        ).dt.total_seconds() / 3600
        plt.figure(figsize=(10, 6))
        plt.barh(rows["job_id"], rows["estimated_duration_hours"], left=left)
        plt.xlabel("Hours from forecast start")
        plt.title(f"Jobs scheduled by {name.replace('_', ' ').title()}")
        plt.tight_layout()
        plt.savefig(output / f"jobs_{name}.png", dpi=150)
        plt.close()
    plt.figure(figsize=(7, 4))
    plt.bar(comparison["scheduler"], comparison["total_estimated_emissions_kgco2e"])
    plt.ylabel("Estimated kgCO2e")
    plt.title("Scheduler emissions comparison")
    plt.tight_layout()
    plt.savefig(output / "emissions_comparison.png", dpi=150)
    plt.close()
