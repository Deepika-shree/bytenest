import secrets
from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: str = "development"
    database_url: str = "postgresql+psycopg2://bytenest:bytenest@localhost:5432/bytenest"
    secret_key: str = ""
    access_token_minutes: int = 480
    cors_origins: str = "http://localhost:5173"
    frontend_url: str = "http://localhost:5173"

    cookie_secure: bool = False
    cookie_domain: str | None = None
    cookie_samesite: str = "lax"

    email_provider: str = "smtp"
    notify_email: str = "bytenesttechnologies06@gmail.com"
    mail_from_email: str = "bytenesttechnologies06@gmail.com"
    mail_from_name: str = "ByteNest"
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_timeout: int = 15
    send_visitor_ack: bool = True

    contact_limit: int = 5
    contact_window: int = 3600
    signup_limit: int = 10
    signup_window: int = 3600
    login_limit: int = 5
    login_window: int = 300
    reply_limit: int = 30
    reply_window: int = 3600
    duplicate_window_hours: int = 24

    @model_validator(mode="after")
    def _check(self):
        if not self.secret_key:
            if self.environment == "production":
                raise ValueError("SECRET_KEY must be set in production")
            self.secret_key = secrets.token_urlsafe(48)  # ephemeral: sessions reset on restart
        if self.environment == "production":
            if len(self.secret_key) < 32:
                raise ValueError("SECRET_KEY must be at least 32 characters")
            if not self.cookie_secure:
                raise ValueError("COOKIE_SECURE must be true in production")
        return self

    @property
    def cors_list(self) -> list[str]:
        return [o.strip().rstrip("/") for o in self.cors_origins.split(",") if o.strip()]

    @property
    def docs_enabled(self) -> bool:
        return self.environment != "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
