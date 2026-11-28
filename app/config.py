from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Loads API settings from environment variables and local env files."""

    model_config = SettingsConfigDict(
        env_file=(".env", "atlas-credentials.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    mongodb_uri: str = ""
    mongodb_db: str = "art_exhibition"
    cors_origins: str = "http://localhost:3000"

    @property
    def use_memory(self) -> bool:
        """True when no Mongo URI is set — serve the fake seed catalog in memory."""
        return not self.mongodb_uri.strip()

    @property
    def cors_origin_list(self) -> list[str]:
        """Splits comma-separated CORS origins into a clean list."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Returns a cached Settings instance for the process lifetime."""
    return Settings()
