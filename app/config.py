from __future__ import annotations

from functools import lru_cache
from zoneinfo import ZoneInfo

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # Telegram
    bot_token: str = Field(alias="BOT_TOKEN")
    webhook_base_url: str = Field(alias="WEBHOOK_BASE_URL")
    webhook_path: str = Field("/telegram/webhook", alias="WEBHOOK_PATH")
    webhook_secret: str = Field(alias="WEBHOOK_SECRET")

    # App
    app_env: str = Field("production", alias="APP_ENV")
    app_timezone: str = Field("Europe/Moscow", alias="APP_TIMEZONE")
    log_level: str = Field("INFO", alias="LOG_LEVEL")

    # PostgreSQL
    postgres_host: str = Field("db", alias="POSTGRES_HOST")
    postgres_port: int = Field(5432, alias="POSTGRES_PORT")
    postgres_db: str = Field(..., alias="POSTGRES_DB")
    postgres_user: str = Field(..., alias="POSTGRES_USER")
    postgres_password: str = Field(..., alias="POSTGRES_PASSWORD")

    # Redis (FSM storage)
    redis_url: str = Field("redis://redis:6379/0", alias="REDIS_URL")

    # Cross-service comms (patient service)
    internal_api_token: str = Field(alias="INTERNAL_API_TOKEN")
    peer_api_base_url: str = Field("", alias="PEER_API_BASE_URL")
    peer_bot_username: str = Field("", alias="PEER_BOT_USERNAME")

    # Comma-separated Telegram IDs allowed to register. Empty = open.
    # Used until Phase 1 ships invite-based onboarding.
    bootstrap_allowlist: str = Field("", alias="BOOTSTRAP_ALLOWLIST")

    @field_validator("webhook_base_url", "peer_api_base_url")
    @classmethod
    def _strip_slash(cls, v: str) -> str:
        return v.rstrip("/") if v else v

    @property
    def database_url_async(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def database_url_sync(self) -> str:
        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def webhook_url(self) -> str:
        return f"{self.webhook_base_url}{self.webhook_path}"

    @property
    def tz(self) -> ZoneInfo:
        return ZoneInfo(self.app_timezone)

    @property
    def allowlisted_ids(self) -> set[int]:
        out: set[int] = set()
        for chunk in (self.bootstrap_allowlist or "").split(","):
            chunk = chunk.strip()
            if chunk.isdigit():
                out.add(int(chunk))
        return out


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
