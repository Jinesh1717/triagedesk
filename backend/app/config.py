import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent
DATA_DIR = BASE_DIR / "app" / "data"
LOGS_DIR = ROOT_DIR / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR = ROOT_DIR / "docs" / "samples"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

class Settings(BaseSettings):
    app_name: str = "TriageDesk"
    environment: str = "development"
    database_url: str = str(BASE_DIR / "triagedesk.db")
    gemini_api_key: str = ""
    fault_injection_enabled: bool = False
    fault_tool_name: str = "threat_intel_lookup"
    fault_failure_count: int = 1
    tool_log_file: str = str(LOGS_DIR / "tool_calls.jsonl")

    model_config = SettingsConfigDict(env_file=".env", extra="allow")

settings = Settings()
