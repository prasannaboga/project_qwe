import json
import os
from typing import Annotated, Any

from dotenv import find_dotenv
from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


def _get_env_file() -> str:
    """Identify .env vs .env.test using python-dotenv find_dotenv based on ENV mode."""
    if "ENV_FILE" in os.environ:
        return os.environ["ENV_FILE"]
    env_mode = os.getenv("ENV", os.getenv("ENVIRONMENT", "development")).lower()
    target = ".env.test" if env_mode == "test" else ".env"
    return find_dotenv(target) or target


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    ENV: str = "development"
    DATABASE_URL: str = "sqlite:///data/development.sqlite"
    MCP_TODOS_PROGRESS_DELAY_SECONDS: int = 0
    USERS_CSV_FILE: str = "data/demo_users_details.csv"
    CORS_ALLOWED_ORIGINS: Annotated[list[str], NoDecode] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    model_config = SettingsConfigDict(
        env_file=_get_env_file(),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("CORS_ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_cors_allowed_origins(cls, value: Any) -> list[str]:
        """Parse comma-separated or JSON-encoded CORS origin lists."""
        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                return []
            if raw.startswith("["):
                parsed = json.loads(raw)
                if not isinstance(parsed, list):
                    raise ValueError("CORS_ALLOWED_ORIGINS JSON value must be a list")
                items = parsed
            else:
                items = raw.split(",")
        elif isinstance(value, (list, tuple)):
            items = list(value)
        else:
            raise ValueError("CORS_ALLOWED_ORIGINS must be a list or comma-separated string")

        return [str(item).strip().rstrip("/") for item in items if str(item).strip()]

    @model_validator(mode="after")
    def validate_mcp_todos_progress_delay(self) -> "Settings":
        """Allow only an off value or the documented progress-demo delay range."""
        delay = self.MCP_TODOS_PROGRESS_DELAY_SECONDS
        if delay != 0 and not 30 <= delay <= 45:
            raise ValueError(
                "MCP_TODOS_PROGRESS_DELAY_SECONDS must be 0 or between 30 and 45 seconds"
            )
        return self


settings = Settings()
