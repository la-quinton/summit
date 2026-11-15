from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Validated application settings sourced from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "SUMMIT API"
    environment: Literal["development", "test", "staging", "production"] = "development"
    database_url: str = "postgresql://maths:maths@localhost:5432/maths_db"
    secret_key: SecretStr = SecretStr("local-development-only-change-me")
    cors_origins: str = "http://localhost:5173"
    access_token_expire_minutes: int = Field(default=60 * 24, ge=1, le=60 * 24 * 30)
    sql_echo: bool = False

    @property
    def cors_origin_list(self) -> list[str]:
        """Return configured CORS origins as a clean list."""
        origins = [
            origin.strip().rstrip("/")
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]
        if "*" in origins:
            raise ValueError("Wildcard CORS origins are not supported when credentials are enabled")
        return origins

    def validate_production_security(self) -> None:
        """Reject known development secrets when running in production."""
        if self.environment == "production":
            secret = self.secret_key.get_secret_value()
            if (
                secret == "local-development-only-change-me"
                or len(secret) < 32
                or any(marker in secret.lower() for marker in ("replace_with", "change_me", "placeholder"))
            ):
                raise ValueError(
                    "SECRET_KEY must be a unique value of at least 32 characters in production."
                )
            if "*" in self.cors_origin_list or not self.cors_origin_list:
                raise ValueError("Production CORS_ORIGINS must list explicit trusted origins")
            if not self.database_url.startswith(("postgresql://", "postgresql+psycopg2://")):
                raise ValueError("Production DATABASE_URL must use PostgreSQL")
            if "maths:maths@" in self.database_url:
                raise ValueError("DATABASE_URL must not use the local development credentials in production.")
            if any(marker in self.database_url.lower() for marker in ("replace_with", "change_me", "placeholder")):
                raise ValueError("DATABASE_URL still contains placeholder credentials.")
            if "your-domain" in ",".join(self.cors_origin_list).lower() or ".example" in ",".join(self.cors_origin_list).lower():
                raise ValueError("CORS_ORIGINS must contain your real public origin, not the example placeholder.")
            if any(
                host in origin
                for origin in self.cors_origin_list
                for host in ("localhost", "127.0.0.1", "0.0.0.0")
            ):
                raise ValueError("CORS_ORIGINS must not contain localhost origins in production.")


@lru_cache
def get_settings() -> Settings:
    """Return one cached settings instance for the application process."""
    settings = Settings()
    settings.validate_production_security()
    return settings
