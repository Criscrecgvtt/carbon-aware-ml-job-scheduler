# Carbon-Aware ML Job Scheduler

**A reproducible Python service that shifts flexible ML workloads to lower-carbon time windows while respecting deadlines, priorities, and compute capacity.**

![CI](https://github.com/Criscrecgvtt/carbon-aware-ml-job-scheduler/actions/workflows/ci.yml/badge.svg)

![Interactive scheduler dashboard](docs/dashboard.png)

## Why it matters

Evaluation, feature extraction, and batch inference can often move by a few hours. Since electricity carbon intensity changes throughout the day, scheduling flexible work can reduce estimated operational emissions without changing a model or buying hardware. This portfolio project implements that idea as an inspectable system with synthetic data, three schedulers, carbon accounting, simulation, reports, tests, and a typed API.

## Problem and architecture

Jobs have release times, deadlines, durations, priorities, power estimates, and flexibility flags. A legal schedule must start after release, finish before deadline, stay within parallel capacity, start fixed work promptly, and protect high-priority work.

```text
Synthetic generator -> jobs + hourly carbon forecast
                              |
                    Scheduling engine
                 ASAP | Priority | Carbon-aware
                              |
                  CSV, metrics, figures, API
```

The carbon-aware greedy score is `average window intensity + priority delay penalty`. Fixed jobs receive an effectively infinite delay penalty; high-priority delays beyond six hours receive a large penalty. Fractional durations reserve rounded-up hourly capacity. Infeasible jobs are marked `unscheduled` rather than violating constraints.

## Structure

```text
data/                         synthetic inputs and generated schedule
notebooks/                    EDA and strategy comparison
reports/                      figures and evaluation narrative
scripts/                      reproducible entry points
src/carbon_aware_scheduler/   data, scheduler, metrics, simulation, API
tests/                        unit, constraint, carbon, and API tests
```

## Stack

Python 3.11+, pandas, NumPy, Matplotlib, FastAPI, Pydantic, Uvicorn, pytest, Ruff, and python-dotenv. No GPU, external API, or private dataset is required.

## Install

```bash
git clone https://github.com/Criscrecgvtt/carbon-aware-ml-job-scheduler.git
cd carbon-aware-ml-job-scheduler
python -m venv .venv
```

Activate it (`.venv\Scripts\activate` on Windows or `source .venv/bin/activate` on macOS/Linux), then:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Optionally copy `.env.example` to `.env` (`Copy-Item .env.example .env` in PowerShell).

## Run

```bash
python scripts/generate_data.py
python scripts/run_scheduler.py
python scripts/run_simulation.py
python scripts/generate_dashboard_preview.py
python scripts/run_api.py
```

Open `http://127.0.0.1:8000/docs` for interactive API documentation.

### Interactive dashboard

Open `http://127.0.0.1:8000/` after starting the API. The dashboard is designed for people, not only API clients: switch between scheduling strategies, step through individual jobs, use autoplay, inspect timing and deadline decisions, and see the emissions-versus-delay trade-off update live.

## API

`POST /schedule` accepts jobs, an hourly forecast, `scheduler_type` (`baseline`, `priority`, or `carbon_aware`), and `compute_capacity`.

```json
{
  "jobs": [{
    "job_id": "train-001", "job_type": "training",
    "estimated_duration_hours": 2,
    "earliest_start_time": "2026-01-01T00:00:00",
    "deadline": "2026-01-01T08:00:00", "priority": "medium",
    "estimated_power_kw": 2.5, "flexible": true,
    "owner_team": "recommendations", "created_at": "2025-12-31T22:00:00"
  }],
  "carbon_intensity_forecast": [
    {"timestamp":"2026-01-01T00:00:00","carbon_intensity_gco2_per_kwh":380},
    {"timestamp":"2026-01-01T01:00:00","carbon_intensity_gco2_per_kwh":350},
    {"timestamp":"2026-01-01T02:00:00","carbon_intensity_gco2_per_kwh":120},
    {"timestamp":"2026-01-01T03:00:00","carbon_intensity_gco2_per_kwh":100}
  ],
  "scheduler_type": "carbon_aware", "compute_capacity": 1
}
```

Example response:

```json
{
  "scheduler_type":"carbon_aware",
  "scheduled_jobs":[{"job_id":"train-001","scheduled_start_time":"2026-01-01T02:00:00","scheduled_end_time":"2026-01-01T04:00:00","status":"scheduled","estimated_emissions_kgco2e":0.55}],
  "total_estimated_emissions_kgco2e":0.55,
  "missed_deadlines":0,
  "carbon_reduction_vs_baseline_percent":69.86,
  "explanation":"Flexible jobs move toward lower-carbon windows; fixed and high-priority jobs receive stronger delay protection."
}
```

The forecast must contain every hourly slot required by candidate windows.

## Results and reporting

With the committed seed and two-worker capacity, the carbon-aware strategy reduces estimated emissions from **113.174 kgCO2e to 102.586 kgCO2e (9.36%)**. Average delay increases from **1.50 to 4.34 hours**, making the operational trade-off explicit rather than hiding it.

The simulation also reports scheduled intensity, missed deadlines, priority-weighted delay, and utilization. It regenerates carbon, schedule, and emissions figures under `reports/figures/`; see [the report](reports/scheduler_report.md) and [analysis notebook](notebooks/01_workload_and_carbon_analysis.ipynb).

```bash
pytest
ruff check .
ruff format --check .
```

## Limitations and next steps

The project assumes hourly slots, constant power, known runtimes, and perfect synthetic forecasts. The greedy algorithm is auditable and fast but not globally optimal. Future work could add mixed-integer optimization, uncertainty, preemption, machine-specific power curves, runtime prediction, and an optional real-grid adapter.

## Skills demonstrated

Constraint modeling, modular typed Python, reproducible synthetic data, simulation, carbon accounting, visualization, FastAPI/Pydantic design, automated tests, packaging, and developer documentation.

## Confidentiality note

Every workload, team, region, timestamp, and grid measurement is fictional and generated in this repository. No private company data, confidential internship information, or external API is used.

## License

Released under the [MIT License](LICENSE).
