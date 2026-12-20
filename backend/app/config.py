"""Application configuration using Pydantic Settings."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-based application settings."""

    app_name: str = "DevBridge"
    environment: str = "development"
    debug: bool = True

    # Security
    secret_key: str = "devbridge-insecure-dev-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440

    # MongoDB
    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "devbridge"

    # CORS
    frontend_url: str = "http://localhost:5173"

    # GitHub API & OAuth
    github_client_id: str = ""
    github_client_secret: str = ""
    github_redirect_uri: str = "http://localhost:5173/auth/github/callback"
    github_token: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
