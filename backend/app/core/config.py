"""
Core configuration management using Pydantic Settings.
Loads configuration from environment variables and .env files.
"""

from functools import lru_cache
from typing import Any, List

from pydantic import Field, PostgresDsn, RedisDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = Field(default="Master Analytics Hub", alias="APP_NAME")
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    debug: bool = Field(default=False, alias="DEBUG")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # API Configuration
    api_v1_prefix: str = Field(default="/api/v1", alias="API_V1_PREFIX")
    cors_origins: List[str] = Field(
        default=["http://localhost:3000"], alias="CORS_ORIGINS"
    )
    api_key_header: str = Field(default="X-API-Key", alias="API_KEY_HEADER")

    # Database
    database_url: PostgresDsn = Field(
        default="postgresql+asyncpg://postgres:password@localhost:5432/analytics_hub",
        alias="DATABASE_URL",
    )
    database_pool_size: int = Field(default=20, alias="DATABASE_POOL_SIZE")
    database_max_overflow: int = Field(default=0, alias="DATABASE_MAX_OVERFLOW")
    database_echo: bool = Field(default=False, alias="DATABASE_ECHO")

    # Redis
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    redis_cache_ttl: int = Field(default=300, alias="REDIS_CACHE_TTL")
    redis_session_ttl: int = Field(default=3600, alias="REDIS_SESSION_TTL")

    # Microsoft Authentication
    azure_ad_tenant_id: str = Field(alias="AZURE_AD_TENANT_ID")
    azure_ad_client_id: str = Field(alias="AZURE_AD_CLIENT_ID")
    azure_ad_client_secret: str = Field(alias="AZURE_AD_CLIENT_SECRET")
    azure_ad_authority: str = Field(
        default="https://login.microsoftonline.com/{tenant_id}",
        alias="AZURE_AD_AUTHORITY",
    )
    azure_ad_redirect_uri: str = Field(
        default="http://localhost:8000/api/v1/auth/callback",
        alias="AZURE_AD_REDIRECT_URI",
    )
    azure_ad_scopes: List[str] = Field(
        default=["openid", "profile", "email", "User.Read"],
        alias="AZURE_AD_SCOPES",
    )

    # JWT Configuration
    jwt_secret_key: str = Field(alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = Field(
        default=30, alias="JWT_ACCESS_TOKEN_EXPIRE_MINUTES"
    )
    jwt_refresh_token_expire_days: int = Field(
        default=7, alias="JWT_REFRESH_TOKEN_EXPIRE_DAYS"
    )

    # Rate Limiting
    rate_limit_per_minute: int = Field(default=100, alias="RATE_LIMIT_PER_MINUTE")
    rate_limit_burst: int = Field(default=150, alias="RATE_LIMIT_BURST")

    # Security
    allowed_hosts: List[str] = Field(
        default=["localhost", "127.0.0.1"], alias="ALLOWED_HOSTS"
    )
    secure_cookies: bool = Field(default=False, alias="SECURE_COOKIES")

    # Observability
    enable_telemetry: bool = Field(default=True, alias="ENABLE_TELEMETRY")
    otel_service_name: str = Field(
        default="analytics-hub-backend", alias="OTEL_SERVICE_NAME"
    )
    otel_exporter_endpoint: str = Field(
        default="http://localhost:4318", alias="OTEL_EXPORTER_ENDPOINT"
    )

    # Metrics Aggregation
    aggregation_schedule_hour: int = Field(
        default=2, alias="AGGREGATION_SCHEDULE_HOUR"
    )
    aggregation_batch_size: int = Field(default=10000, alias="AGGREGATION_BATCH_SIZE")

    # Data Retention
    event_retention_days: int = Field(default=730, alias="EVENT_RETENTION_DAYS")
    audit_log_retention_days: int = Field(
        default=1095, alias="AUDIT_LOG_RETENTION_DAYS"
    )

    @field_validator("azure_ad_authority")
    @classmethod
    def format_authority(cls, v: str, info) -> str:
        """Replace {tenant_id} placeholder in authority URL."""
        if "{tenant_id}" in v and info.data.get("azure_ad_tenant_id"):
            return v.format(tenant_id=info.data["azure_ad_tenant_id"])
        return v

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.environment.lower() == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.environment.lower() == "development"


@lru_cache
def get_settings() -> Settings:
    """
    Get cached settings instance.
    Uses lru_cache to ensure settings are only loaded once.
    """
    return Settings()


# Global settings instance
settings = get_settings()
