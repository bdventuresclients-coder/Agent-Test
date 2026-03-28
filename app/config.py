from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    secret_key: str = "dev-secret-key-change-me"
    database_url: str = "sqlite:///./leads.db"
    base_url: str = "http://localhost:8000"

    # UI login
    app_username: str = "admin"
    app_password: str = "changeme"

    # Redis / Celery
    redis_url: str = "redis://localhost:6379/0"

    # Apollo
    apollo_api_key: str = ""

    # Anthropic
    anthropic_api_key: str = ""

    # Gmail OAuth2
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/v1/email-accounts/gmail/callback"

    # Calendly default
    calendly_link: str = ""

    # Encryption key for SMTP passwords
    encryption_key: str = ""

    # Email limits
    default_daily_email_limit: int = 40


@lru_cache
def get_settings() -> Settings:
    return Settings()
