import pandas as pd
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from carbon_aware_scheduler.metrics.carbon import add_emissions
from carbon_aware_scheduler.metrics.evaluation import evaluate_schedule
from carbon_aware_scheduler.scheduler import (
    schedule_as_soon_as_possible,
    schedule_by_priority,
    schedule_carbon_aware,
)

from .dashboard import render_dashboard
from .schemas import ScheduledJob, ScheduleRequest, ScheduleResponse

app = FastAPI(title="Carbon-Aware ML Job Scheduler", version="0.1.0")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def dashboard():
    """Show a visual summary of the generated scheduling experiment."""
    return render_dashboard()


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/schedule", response_model=ScheduleResponse)
def schedule(request: ScheduleRequest):
    jobs = pd.DataFrame([x.model_dump() for x in request.jobs])
    forecast = pd.DataFrame([x.model_dump() for x in request.carbon_intensity_forecast])
    forecast["timestamp"] = pd.to_datetime(forecast["timestamp"])
    baseline = schedule_as_soon_as_possible(jobs, forecast, request.compute_capacity)
    baseline_total = evaluate_schedule(baseline, forecast, request.compute_capacity)[
        "total_estimated_emissions_kgco2e"
    ]
    strategies = {
        "baseline": schedule_as_soon_as_possible,
        "priority": schedule_by_priority,
        "carbon_aware": schedule_carbon_aware,
    }
    result = strategies[request.scheduler_type](jobs, forecast, request.compute_capacity)
    enriched = add_emissions(result, forecast)
    metrics = evaluate_schedule(result, forecast, request.compute_capacity, float(baseline_total))
    explanation = {
        "baseline": "Jobs are placed in their earliest feasible capacity window.",
        "priority": "Urgent and high-priority jobs claim feasible capacity first.",
        "carbon_aware": (
            "Flexible jobs move toward lower-carbon windows; fixed and high-priority jobs "
            "receive stronger delay protection."
        ),
    }[request.scheduler_type]
    output = [
        ScheduledJob(
            job_id=str(r.job_id),
            scheduled_start_time=None
            if pd.isna(r.scheduled_start_time)
            else r.scheduled_start_time,
            scheduled_end_time=None if pd.isna(r.scheduled_end_time) else r.scheduled_end_time,
            status=str(r.status),
            estimated_emissions_kgco2e=round(float(r.estimated_emissions_kgco2e), 3),
        )
        for r in enriched.itertuples()
    ]
    return ScheduleResponse(
        scheduler_type=request.scheduler_type,
        scheduled_jobs=output,
        total_estimated_emissions_kgco2e=float(metrics["total_estimated_emissions_kgco2e"]),
        missed_deadlines=int(metrics["missed_deadlines"]),
        carbon_reduction_vs_baseline_percent=metrics["carbon_reduction_vs_baseline_percent"],
        explanation=explanation,
    )
