import pandas as pd
import pytest


@pytest.fixture
def forecast():
    return pd.DataFrame(
        {
            "timestamp": pd.date_range("2026-01-01", periods=12, freq="h"),
            "region": "synthetic",
            "carbon_intensity_gco2_per_kwh": [
                400,
                380,
                360,
                340,
                120,
                100,
                110,
                300,
                350,
                400,
                420,
                410,
            ],
            "renewable_share": 0.5,
            "grid_load_level": "medium",
        }
    )


@pytest.fixture
def jobs():
    base = {"owner_team": "test", "created_at": pd.Timestamp("2025-12-31 22:00")}
    return pd.DataFrame(
        [
            {
                **base,
                "job_id": "job-a",
                "job_type": "training",
                "estimated_duration_hours": 2,
                "earliest_start_time": pd.Timestamp("2026-01-01 00:00"),
                "deadline": pd.Timestamp("2026-01-01 09:00"),
                "priority": "low",
                "estimated_power_kw": 2.0,
                "flexible": True,
            },
            {
                **base,
                "job_id": "job-b",
                "job_type": "evaluation",
                "estimated_duration_hours": 2,
                "earliest_start_time": pd.Timestamp("2026-01-01 00:00"),
                "deadline": pd.Timestamp("2026-01-01 04:00"),
                "priority": "high",
                "estimated_power_kw": 1.0,
                "flexible": False,
            },
        ]
    )
