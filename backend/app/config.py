from functools import lru_cache
from typing import Literal

from pydantic import AnyHttpUrl, EmailStr, PostgresDsn, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "Portfolio API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"

    # Security
    SECRET_KEY: str = 'changeme'
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # Database
    DATABASE_URL: PostgresDsn = 'postgresql://user:password@localhost:5432/portfolio_db'

    # CORS

    #   CORS_ORIGINS=http://localhost:3000,https://meuportfolio.vercel.app
    CORS_ORIGINS: list[AnyHttpUrl] = []

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list) -> list:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

    ALLOWED_HOSTS: list[str] = ["*"]

    @field_validator("ALLOWED_HOSTS", mode="before")
    @classmethod
    def parse_allowed_hosts(cls, value: str | list) -> list:
        if isinstance(value, str):
            return [h.strip() for h in value.split(",") if h.strip()]
        return value

    # Email (optional — for future "contact me" feature)
    SMTP_HOST: str | None = None
    SMTP_PORT: int = 587
    SMTP_USER: EmailStr | None = None
    SMTP_PASSWORD: str | None = None
    EMAIL_FROM: EmailStr | None = None

    # Cross-field validation
    @model_validator(mode="after")
    def validate_production_settings(self) -> "Settings":
        if self.ENVIRONMENT == "production":
            insecure = {"changeme", "secret", "mysecretkey", "your-secret-key"}
            if self.SECRET_KEY.lower() in insecure:
                raise ValueError(
                    "SECRET_KEY is insecure. Generate one with: "
                    "python -c \"import secrets; print(secrets.token_hex(32))\""
                )
            if not self.CORS_ORIGINS:
                raise ValueError(
                    "CORS_ORIGINS must be set explicitly in production."
                )
            if self.ALLOWED_HOSTS == ["*"]:
                raise ValueError(
                    "ALLOWED_HOSTS must not be '*' in production."
                )
        return self

    # ------------------------------------------------------------------
    # Convenience properties
    # ------------------------------------------------------------------

    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"

    @property
    def database_url_str(self) -> str:
        """Return DATABASE_URL as a plain string (SQLAlchemy requires it)."""
        return str(self.DATABASE_URL)

@lru_cache
def get_settings() -> Settings:
    return Settings()


settings: Settings = get_settings()