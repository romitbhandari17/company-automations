"""Application configuration, loaded from environment variables / .env file."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Default to a local SQLite file so the app runs with zero external
    # dependencies in dev. Set DATABASE_URL to a Postgres DSN in production,
    # e.g. postgresql+psycopg2://user:pass@host:5432/dbname
    database_url: str = "sqlite:///./interview_platform.db"

    jwt_secret_key: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 60 * 24 * 7  # 7 days


settings = Settings()
