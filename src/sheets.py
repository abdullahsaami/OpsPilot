"""Google Sheets adapter for Stage 1 (Colab + Sheets) deployment.

Credentials are NEVER stored in the repository or in a notebook. The adapter
reads either ``GOOGLE_APPLICATION_CREDENTIALS`` (path to a service-account JSON
key) or ``OPSPILOT_SERVICE_ACCOUNT_JSON`` (the JSON itself, convenient for
Colab secrets), plus ``OPSPILOT_SPREADSHEET_ID``.

Install optional dependencies with::

    pip install google-api-python-client google-auth
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass

import pandas as pd

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]


class SheetsConfigurationError(RuntimeError):
    """Raised when Sheets credentials or configuration are missing."""


@dataclass
class SheetsConfig:
    spreadsheet_id: str = ""
    tasks_tab: str = "Tasks"
    employees_tab: str = "Employees"
    alerts_tab: str = "Alerts"
    credentials_path: str = ""
    credentials_json: str = ""

    @classmethod
    def from_env(cls) -> "SheetsConfig":
        cfg = cls(
            spreadsheet_id=os.environ.get("OPSPILOT_SPREADSHEET_ID", ""),
            tasks_tab=os.environ.get("OPSPILOT_TASKS_TAB", "Tasks"),
            employees_tab=os.environ.get("OPSPILOT_EMPLOYEES_TAB", "Employees"),
            alerts_tab=os.environ.get("OPSPILOT_ALERTS_TAB", "Alerts"),
            credentials_path=os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", ""),
            credentials_json=os.environ.get("OPSPILOT_SERVICE_ACCOUNT_JSON", ""),
        )
        if not cfg.spreadsheet_id:
            raise SheetsConfigurationError("Set OPSPILOT_SPREADSHEET_ID to your Google Sheet ID.")
        if not (cfg.credentials_path or cfg.credentials_json):
            raise SheetsConfigurationError(
                "Set GOOGLE_APPLICATION_CREDENTIALS (path) or "
                "OPSPILOT_SERVICE_ACCOUNT_JSON (Colab secret) with service-account credentials."
            )
        return cfg


def frame_from_values(values: list[list]) -> pd.DataFrame:
    """Convert Google Sheets A1 values (first row = header) into a DataFrame."""
    if not values:
        return pd.DataFrame()
    header = [str(h).strip() for h in values[0]]
    rows = [row + [""] * (len(header) - len(row)) for row in values[1:]]
    return pd.DataFrame(rows, columns=header)


def frame_to_values(df: pd.DataFrame) -> list[list]:
    return [list(df.columns)] + [
        ["" if pd.isna(v) else str(v) for v in row]
        for row in df.itertuples(index=False, name=None)
    ]


class SheetsClient:
    """Thin wrapper around the Google Sheets v4 API."""

    def __init__(self, config: SheetsConfig | None = None):
        self.config = config or SheetsConfig.from_env()
        try:
            from google.oauth2 import service_account
            from googleapiclient.discovery import build
        except ImportError as exc:
            raise SheetsConfigurationError(
                "Google Sheets dependencies are not installed. Run: "
                "pip install google-api-python-client google-auth"
            ) from exc

        if self.config.credentials_json:
            info = json.loads(self.config.credentials_json)
            credentials = service_account.Credentials.from_service_account_info(info, scopes=SCOPES)
        else:
            credentials = service_account.Credentials.from_service_account_file(
                self.config.credentials_path, scopes=SCOPES
            )
        self.service = build("sheets", "v4", credentials=credentials, cache_discovery=False)

    def read_tab(self, tab: str) -> pd.DataFrame:
        result = self.service.spreadsheets().values().get(
            spreadsheetId=self.config.spreadsheet_id, range=f"'{tab}'!A:ZZ"
        ).execute()
        return frame_from_values(result.get("values", []))

    def clear_and_write(self, tab: str, df: pd.DataFrame) -> int:
        self.service.spreadsheets().values().clear(
            spreadsheetId=self.config.spreadsheet_id, range=f"'{tab}'!A:ZZ", body={}
        ).execute()
        values = frame_to_values(df)
        self.service.spreadsheets().values().update(
            spreadsheetId=self.config.spreadsheet_id,
            range=f"'{tab}'!A1",
            valueInputOption="RAW",
            body={"values": values},
        ).execute()
        return len(df)

    def load_tasks(self) -> pd.DataFrame:
        return self.read_tab(self.config.tasks_tab)

    def load_employees(self) -> pd.DataFrame:
        return self.read_tab(self.config.employees_tab)

    def publish_alerts(self, alerts: pd.DataFrame) -> int:
        return self.clear_and_write(self.config.alerts_tab, alerts)
