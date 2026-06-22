"""Project configuration and portable paths."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables."""

    region: str = os.getenv("CARBON_REGION", "eu-west-synthetic")
    compute_capacity: int = int(os.getenv("COMPUTE_CAPACITY", "2"))
    random_seed: int = int(os.getenv("RANDOM_SEED", "42"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    raw_data_dir: Path = PROJECT_ROOT / "data" / "raw"
    processed_data_dir: Path = PROJECT_ROOT / "data" / "processed"
    figures_dir: Path = PROJECT_ROOT / "reports" / "figures"


settings = Settings()
