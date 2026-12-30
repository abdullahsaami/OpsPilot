"""Shared test fixtures and tiny hand-verifiable datasets."""

from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from src.config import Config
from src.data_processing import load_employees, load_tasks
from src.paths import DATA_DIR

DEMO_AS_OF = date(2026, 12, 30)
DEMO_CONFIG = Config(as_of=DEMO_AS_OF)


@pytest.fixture(scope="session")
def demo_config() -> Config:
    return DEMO_CONFIG


@pytest.fixture(scope="session")
def raw_tasks() -> pd.DataFrame:
    return load_tasks(DATA_DIR / "sample_data.csv")


@pytest.fixture(scope="session")
def raw_employees() -> pd.DataFrame:
    return load_employees(DATA_DIR / "employees.csv")


@pytest.fixture(scope="session")
def tasks(raw_tasks: pd.DataFrame, raw_employees: pd.DataFrame) -> pd.DataFrame:
    from src.data_processing import enrich_tasks
    return enrich_tasks(raw_tasks, raw_employees, DEMO_CONFIG)
