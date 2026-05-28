from __future__ import annotations

from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Base path for the repository
    repo_root: Path = Path(__file__).resolve().parent.parent

    # Directory names
    agents_dir: str = "agents"
    runs_dir: str = "runs"
    images_dir: str = "images"

    # Ollama configuration
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "gemma4:31b-cloud"
    ollama_timeout_seconds: int = 300

    # API configuration
    api_title: str = "Agents Cameron API"
    api_version: str = "0.1.0"
    cors_origins: list[str] = ["*"]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

settings = Settings()
