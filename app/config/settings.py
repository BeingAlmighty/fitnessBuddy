from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator
from functools import lru_cache


class Settings(BaseSettings):
    database_url: str = Field(..., min_length=1)
    clerk_issuer_url: str = Field(..., min_length=1)
    clerk_jwks_url: str = Field(..., min_length=1)
    google_api_key: str = Field(..., min_length=1)

    environment: str = "development"

    cors_origins: list[str] = Field(default_factory=lambda: [
        "http://localhost:3000",
        "http://localhost:5173"
    ])

    @field_validator("environment")
    @classmethod
    def normalize_env(cls, v: str) -> str:
        return v.lower()

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


@lru_cache()
def get_settings() -> Settings:
    return Settings()