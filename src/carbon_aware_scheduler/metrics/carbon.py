"""Carbon accounting helpers."""

import pandas as pd

from carbon_aware_scheduler.scheduler.optimizer import window_average_intensity


def add_emissions(schedule: pd.DataFrame, forecast: pd.DataFrame) -> pd.DataFrame:
    result = schedule.copy()
    intensities, emissions = [], []
    for _, row in result.iterrows():
        if row["status"] != "scheduled":
            intensities.append(float("nan"))
            emissions.append(0.0)
            continue
        intensity = window_average_intensity(
            pd.Timestamp(row["scheduled_start_time"]),
            float(row["estimated_duration_hours"]),
            forecast,
        )
        energy = float(row["estimated_power_kw"]) * float(row["estimated_duration_hours"])
        intensities.append(intensity)
        emissions.append(energy * intensity / 1000)
    result["average_carbon_intensity_gco2_per_kwh"] = intensities
    result["estimated_emissions_kgco2e"] = emissions
    return result


def total_emissions_kg(schedule, forecast) -> float:
    return float(add_emissions(schedule, forecast)["estimated_emissions_kgco2e"].sum())
