from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        extra="ignore",
        hide_input_in_errors=True,
    )
    static_dir: Path | None = None
    secure_cookies: bool = False
    requests_per_minute: int = 30
    s3_bucket: str | None = None
    s3_endpoint_url: str | None = None
    s3_region: str = "us-east-1"
    ai_input_usd_per_million: float | None = Field(default=None, ge=0)
    ai_output_usd_per_million: float | None = Field(default=None, ge=0)
    ai_scene_planning: Literal["model", "outline"] = "model"
    ai_schema_output: bool = False
    ai_timeout_seconds: int = Field(default=35, ge=1, le=150)
    ai_model: str = "gpt-4o-mini"
    ai_base_url: str = "https://api.openai.com/v1"
    ai_api_key: SecretStr | None = None
    openai_api_key: SecretStr | None = None
    database_url: SecretStr

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, value: SecretStr) -> SecretStr:
        try:
            url = make_url(value.get_secret_value())
            if url.drivername == "postgresql+psycopg" and url.host and url.database:
                return value
        except (ArgumentError, ValueError):
            pass
        raise ValueError(
            "DATABASE_URL must specify a postgresql+psycopg host and database"
        )
