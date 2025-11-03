"""Application configuration via Pydantic settings."""

from functools import lru_cache
from pathlib import Path
from typing import List, Optional

from pydantic import AnyHttpUrl, BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AllowedOrigins(BaseModel):
    """Typed representation for CORS origins."""

    origins: List[AnyHttpUrl] = Field(default_factory=list)


class Settings(BaseSettings):
    """Central configuration for the FastAPI service."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = Field(alias="DATABASE_URL")
    redis_url: str = Field(alias="REDIS_URL")
    secret_key: str = Field(alias="SECRET_KEY")

    octopart_api_key: Optional[str] = Field(default=None, alias="OCTOPART_API_KEY")
    mouser_api_key: Optional[str] = Field(default=None, alias="MOUSER_API_KEY")
    digikey_client_id: Optional[str] = Field(default=None, alias="DIGIKEY_CLIENT_ID")
    digikey_client_secret: Optional[str] = Field(default=None, alias="DIGIKEY_CLIENT_SECRET")
    scs_api_key: Optional[str] = Field(default=None, alias="SCS_API_KEY")
    xometry_api_key: Optional[str] = Field(default=None, alias="XOMETRY_API_KEY")

    cors_allowed_origins: AllowedOrigins = Field(
        default_factory=AllowedOrigins, alias="CORS_ALLOWED_ORIGINS"
    )

    cad_storage_path: Path = Field(default=Path("/uploads/cad"), alias="CAD_STORAGE_PATH")
    cad_max_file_size_mb: int = Field(default=100, alias="CAD_MAX_FILE_SIZE_MB")

    api_key_header: Optional[str] = Field(default=None, alias="API_KEY")

    class Config:
        """Backward compatible configuration for Pydantic v1 style aliases."""

        populate_by_name = True

    @property
    def async_database_url(self) -> str:
        """
        Return an async-compatible SQLAlchemy database URL.

        SQLAlchemy leverages psycopg (v3) for both sync and async execution. The async
        driver flavour requires the ``+async`` suffix.
        """
        if "+psycopg_async" in self.database_url:
            return self.database_url
        return self.database_url.replace("+psycopg", "+psycopg_async")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load settings once per process."""

    settings = Settings()
    settings.cad_storage_path.mkdir(parents=True, exist_ok=True)
    return settings


settings = get_settings()

