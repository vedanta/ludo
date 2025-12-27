"""
Backend Configuration Management

Centralized configuration using Pydantic settings with environment variable support.
Optimized for development, staging, and production environments.
"""

import os
from typing import List, Optional
from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    # Application
    APP_NAME: str = "Ludo Game API"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "Premium digital Ludo game backend"
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=False, env="DEBUG")
    PORT: int = Field(default=8000, env="PORT")

    # Database Configuration
    DATABASE_URL: Optional[str] = Field(default=None, env="DATABASE_URL")
    DATABASE_ECHO: bool = Field(default=False, env="DATABASE_ECHO")
    DATABASE_POOL_SIZE: int = Field(default=5, env="DATABASE_POOL_SIZE")
    DATABASE_MAX_OVERFLOW: int = Field(default=10, env="DATABASE_MAX_OVERFLOW")

    # Redis/Cache Configuration
    REDIS_URL: Optional[str] = Field(default=None, env="REDIS_URL")
    CACHE_TTL_SECONDS: int = Field(default=3600, env="CACHE_TTL_SECONDS")  # 1 hour
    GAME_STATE_TTL_SECONDS: int = Field(default=86400, env="GAME_STATE_TTL_SECONDS")  # 24 hours

    # Authentication & Security
    JWT_SECRET_KEY: str = Field(default="dev-secret-change-in-production", env="JWT_SECRET_KEY")
    JWT_ALGORITHM: str = Field(default="HS256", env="JWT_ALGORITHM")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, env="JWT_ACCESS_TOKEN_EXPIRE_MINUTES")
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7, env="JWT_REFRESH_TOKEN_EXPIRE_DAYS")

    # CORS Configuration
    CORS_ORIGINS: Optional[str] = Field(default=None, env="CORS_ORIGINS")
    CORS_ALLOW_CREDENTIALS: bool = Field(default=True, env="CORS_ALLOW_CREDENTIALS")

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = Field(default=True, env="RATE_LIMIT_ENABLED")
    RATE_LIMIT_REQUESTS: int = Field(default=100, env="RATE_LIMIT_REQUESTS")
    RATE_LIMIT_WINDOW_SECONDS: int = Field(default=60, env="RATE_LIMIT_WINDOW_SECONDS")

    # Game Configuration
    MAX_CONCURRENT_GAMES: int = Field(default=1000, env="MAX_CONCURRENT_GAMES")
    GAME_CLEANUP_INTERVAL_MINUTES: int = Field(default=60, env="GAME_CLEANUP_INTERVAL_MINUTES")
    MAX_PLAYERS_PER_GAME: int = Field(default=4, env="MAX_PLAYERS_PER_GAME")
    MIN_PLAYERS_PER_GAME: int = Field(default=2, env="MIN_PLAYERS_PER_GAME")

    # Performance & Monitoring
    PERFORMANCE_MONITORING: bool = Field(default=True, env="PERFORMANCE_MONITORING")
    REQUEST_TIMEOUT_SECONDS: int = Field(default=30, env="REQUEST_TIMEOUT_SECONDS")
    MAX_REQUEST_SIZE_MB: int = Field(default=10, env="MAX_REQUEST_SIZE_MB")

    # Logging Configuration
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FORMAT: str = Field(default="json", env="LOG_FORMAT")  # json | text
    LOG_FILE: Optional[str] = Field(default=None, env="LOG_FILE")

    # Feature Flags
    ENABLE_WEBSOCKETS: bool = Field(default=False, env="ENABLE_WEBSOCKETS")
    ENABLE_AI_OPPONENTS: bool = Field(default=False, env="ENABLE_AI_OPPONENTS")
    ENABLE_TOURNAMENTS: bool = Field(default=False, env="ENABLE_TOURNAMENTS")
    ENABLE_ANALYTICS: bool = Field(default=True, env="ENABLE_ANALYTICS")

    # External Services
    SENTRY_DSN: Optional[str] = Field(default=None, env="SENTRY_DSN")
    ANALYTICS_API_KEY: Optional[str] = Field(default=None, env="ANALYTICS_API_KEY")

    # WebSocket Configuration (for future use)
    WEBSOCKET_HEARTBEAT_INTERVAL: int = Field(default=30, env="WEBSOCKET_HEARTBEAT_INTERVAL")
    WEBSOCKET_TIMEOUT_SECONDS: int = Field(default=60, env="WEBSOCKET_TIMEOUT_SECONDS")
    MAX_WEBSOCKET_CONNECTIONS: int = Field(default=1000, env="MAX_WEBSOCKET_CONNECTIONS")

    @field_validator("ENVIRONMENT")
    @classmethod
    def validate_environment(cls, v):
        """Validate environment value."""
        if v not in ["development", "staging", "production"]:
            raise ValueError("ENVIRONMENT must be one of: development, staging, production")
        return v

    @field_validator("LOG_LEVEL")
    @classmethod
    def validate_log_level(cls, v):
        """Validate log level value."""
        if v not in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]:
            raise ValueError("LOG_LEVEL must be one of: DEBUG, INFO, WARNING, ERROR, CRITICAL")
        return v

    @field_validator("LOG_FORMAT")
    @classmethod
    def validate_log_format(cls, v):
        """Validate log format value."""
        if v not in ["json", "text"]:
            raise ValueError("LOG_FORMAT must be one of: json, text")
        return v

    @property
    def cors_origins(self) -> List[str]:
        """Get parsed CORS origins as list."""
        if not self.CORS_ORIGINS or not self.CORS_ORIGINS.strip():
            return ["http://localhost:3000", "http://localhost:5173"]
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @field_validator("MAX_PLAYERS_PER_GAME")
    @classmethod
    def validate_max_players(cls, v):
        """Validate max players per game."""
        if v < 2 or v > 6:
            raise ValueError("MAX_PLAYERS_PER_GAME must be between 2 and 6")
        return v

    @model_validator(mode="after")
    def validate_player_counts(self):
        """Validate min/max players per game relationship."""
        if self.MIN_PLAYERS_PER_GAME < 2:
            raise ValueError("MIN_PLAYERS_PER_GAME must be at least 2")
        if self.MIN_PLAYERS_PER_GAME > self.MAX_PLAYERS_PER_GAME:
            raise ValueError("MIN_PLAYERS_PER_GAME cannot exceed MAX_PLAYERS_PER_GAME")
        return self

    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.ENVIRONMENT == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.ENVIRONMENT == "production"

    @property
    def is_testing(self) -> bool:
        """Check if running in testing environment."""
        return self.ENVIRONMENT == "testing"

    @property
    def database_url_sync(self) -> Optional[str]:
        """Get synchronous database URL (for migrations)."""
        if not self.DATABASE_URL:
            return None
        return self.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")

    def get_redis_url(self) -> str:
        """Get Redis URL with fallback to in-memory cache."""
        if self.REDIS_URL:
            return self.REDIS_URL
        return "redis://localhost:6379/0" if not self.is_production else "memory://"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Global settings instance
settings = Settings()


# Environment-specific configurations
class DevelopmentSettings(Settings):
    """Development environment specific settings."""

    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"
    DATABASE_ECHO: bool = True
    PERFORMANCE_MONITORING: bool = False
    RATE_LIMIT_ENABLED: bool = False

    class Config:
        env_prefix = "DEV_"


class ProductionSettings(Settings):
    """Production environment specific settings."""

    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    DATABASE_ECHO: bool = False
    PERFORMANCE_MONITORING: bool = True
    RATE_LIMIT_ENABLED: bool = True

    # Stricter production limits
    RATE_LIMIT_REQUESTS: int = 60
    REQUEST_TIMEOUT_SECONDS: int = 10
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 15

    class Config:
        env_prefix = "PROD_"


def get_settings() -> Settings:
    """Get settings instance based on environment."""
    env = os.getenv("ENVIRONMENT", "development")

    if env == "development":
        return DevelopmentSettings()
    elif env == "production":
        return ProductionSettings()
    else:
        return Settings()


# Export the appropriate settings
if settings.ENVIRONMENT == "development":
    settings = DevelopmentSettings()
elif settings.ENVIRONMENT == "production":
    settings = ProductionSettings()