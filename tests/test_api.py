from fastapi.testclient import TestClient

from carbon_aware_scheduler.api.main import app


def test_health():
    response = TestClient(app).get("/health")
    assert response.status_code == 200 and response.json() == {"status": "healthy"}


def test_dashboard():
    response = TestClient(app).get("/")
    assert response.status_code == 200
    assert "Carbon-Aware ML Scheduler" in response.text
    assert "Walk through the schedule" in response.text
    assert "const data=" in response.text


def test_schedule_endpoint_returns_carbon_aware_decision():
    payload = {
        "jobs": [
            {
                "job_id": "api-job",
                "job_type": "training",
                "estimated_duration_hours": 2,
                "earliest_start_time": "2026-01-01T00:00:00",
                "deadline": "2026-01-01T06:00:00",
                "priority": "low",
                "estimated_power_kw": 2.0,
                "flexible": True,
                "owner_team": "synthetic-team",
                "created_at": "2025-12-31T22:00:00",
            }
        ],
        "carbon_intensity_forecast": [
            {
                "timestamp": f"2026-01-01T0{hour}:00:00",
                "region": "synthetic",
                "carbon_intensity_gco2_per_kwh": intensity,
            }
            for hour, intensity in enumerate([400, 380, 100, 90, 300, 320])
        ],
        "scheduler_type": "carbon_aware",
        "compute_capacity": 1,
    }

    response = TestClient(app).post("/schedule", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["scheduled_jobs"][0]["scheduled_start_time"] == "2026-01-01T02:00:00"
    assert body["carbon_reduction_vs_baseline_percent"] > 0
