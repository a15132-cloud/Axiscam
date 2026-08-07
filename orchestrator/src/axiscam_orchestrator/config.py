"""Configuracion centralizada, cargada desde variables de entorno / .env."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    anthropic_api_key: str = ""

    axiscam_agent_model: str = "claude-sonnet-5"
    axiscam_vision_model: str = "claude-sonnet-5"

    cadcam_mode: Literal["simulation", "solidworks_mastercam"] = "simulation"
    cadcam_service_url: str = ""

    default_postprocessor: str = "haas_vf2_mill"

    axiscam_log_level: str = "INFO"

    max_tool_use_iterations: int = 25
    tool_call_max_retries: int = 3


@lru_cache
def get_settings() -> Settings:
    return Settings()
