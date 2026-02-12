import os

from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _is_railway() -> bool:
    return any(
        os.getenv(var)
        for var in ("RAILWAY_ENVIRONMENT", "RAILWAY_PROJECT_ID", "RAILWAY_SERVICE_ID")
    )


ENV_FILE = None if _is_railway() else ".env"


def _normalize_database_url(url: str) -> str:
    if not url:
        return url
    if url.startswith("postgresql+"):
        return url
    if url.startswith("postgresql://"):
        return f"postgresql+psycopg://{url[len('postgresql://'):]}"
    if url.startswith("postgres://"):
        return f"postgresql+psycopg://{url[len('postgres://'):]}"
    return url


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_ignore_empty=True,
        extra="ignore",
    )

    PROJECT_NAME: str = "Ivy Blog API"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"

    DATABASE_URL: str = Field(
        default="postgresql+psycopg://ivy:ivy@localhost:5432/ivy",
        validation_alias=AliasChoices(
            "DATABASE_URL",
            "POSTGRES_URL",
            "POSTGRESQL_URL",
            "DATABASE_PUBLIC_URL",
        ),
    )
    ADMIN_API_KEY: str = "change-me"

    ENABLE_SCALAR: bool = True
    SCALAR_PROXY_URL: str = "https://proxy.scalar.com"
    CORS_ORIGINS: str = Field(default="")
    S3_ENDPOINT: str = "https://gb-lon-1.linodeobjects.com"
    S3_REGION: str = "us-east-1"
    S3_BUCKET: str = "ivy-magazine"
    S3_ACCESS_KEY_ID: str = "ZS4OJGL5HZ60IRNGBTM6"
    S3_SECRET_ACCESS_KEY: str = "I5f72Wef1dHEdjK9dA9FN4nx91p41hGKb4HkmjrZ"
    S3_PRESIGN_EXPIRES_SECONDS: int = 600

    @field_validator("DATABASE_URL")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        normalized = _normalize_database_url(value)
        if _is_railway() and ("localhost" in normalized or "@db:" in normalized):
            raise ValueError(
                "DATABASE_URL aponta para localhost/db. Defina a URL do PostgreSQL do Railway."
            )
        return normalized

    @property
    def cors_origins_list(self) -> list[str]:
        if not self.CORS_ORIGINS:
            return []
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


settings = Settings()
