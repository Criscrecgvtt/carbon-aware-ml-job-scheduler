from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class JobInput(BaseModel):
    job_id: str
    job_type: str
    estimated_duration_hours: float = Field(gt=0)
    earliest_start_time: datetime
    deadline: datetime
    priority: Literal["low", "medium", "high"]
    estimated_power_kw: float = Field(gt=0)
    flexible: bool = True
    owner_team: str = "synthetic-team"
    created_at: datetime

    @model_validator(mode="after")
    def valid_window(self):
        if self.deadline <= self.earliest_start_time:
            raise ValueError("deadline must be after earliest_start_time")
        return self


class CarbonForecastInput(BaseModel):
    timestamp: datetime
    region: str = "synthetic"
    carbon_intensity_gco2_per_kwh: float = Field(ge=0)
    renewable_share: float = Field(default=0.5, ge=0, le=1)
    grid_load_level: Literal["low", "medium", "high"] = "medium"


class ScheduleRequest(BaseModel):
    jobs: list[JobInput] = Field(min_length=1)
    carbon_intensity_forecast: list[CarbonForecastInput] = Field(min_length=1)
    scheduler_type: Literal["baseline", "priority", "carbon_aware"] = "carbon_aware"
    compute_capacity: int = Field(default=1, ge=1)


class ScheduledJob(BaseModel):
    job_id: str
    scheduled_start_time: datetime | None
    scheduled_end_time: datetime | None
    status: str
    estimated_emissions_kgco2e: float


class ScheduleResponse(BaseModel):
    scheduler_type: str
    scheduled_jobs: list[ScheduledJob]
    total_estimated_emissions_kgco2e: float
    missed_deadlines: int
    carbon_reduction_vs_baseline_percent: float | None
    explanation: str
