"""
CAT SRIP — Application Configuration
Reads all settings from environment variables / .env file via pydantic-settings.
"""
from typing import List, Optional
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── App ────────────────────────────────────────────────────
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000,http://127.0.0.1:8000,http://localhost,http://127.0.0.1"

    # ── Database ───────────────────────────────────────────────
    DATABASE_URL: str = (
        "postgresql://cat_srip:change_me_strong_password@localhost:5432/cat_srip_db"
    )
    POSTGRES_USER: str = "cat_srip"
    POSTGRES_PASSWORD: str = "change_me_strong_password"
    POSTGRES_DB: str = "cat_srip_db"

    # ── Redis ──────────────────────────────────────────────────
    REDIS_URL: str = "redis://:change_me_redis_password@localhost:6379/0"
    REDIS_PASSWORD: str = "change_me_redis_password"

    # ── Kafka ──────────────────────────────────────────────────
    KAFKA_BOOTSTRAP_SERVERS: str = "kafka:9092"

    # Kafka topics — single source of truth for topic names
    KAFKA_TOPIC_TELEMETRY: str = "equipment.telemetry"
    KAFKA_TOPIC_ALERTS: str = "equipment.alerts"
    KAFKA_TOPIC_EQUIPMENT_EVENTS: str = "equipment.events"
    KAFKA_TOPIC_RENTAL_EVENTS: str = "rental.events"

    # ── JWT Auth ───────────────────────────────────────────────
    JWT_SECRET_KEY: str = "INSECURE_CHANGE_ME_IN_DOT_ENV"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ── External APIs ──────────────────────────────────────────
    GOOGLE_MAPS_API_KEY: Optional[str] = None
    OPENWEATHER_API_KEY: Optional[str] = None

    # ── File Storage ───────────────────────────────────────────
    UPLOAD_DIR: str = "/app/uploads"
    MAX_UPLOAD_SIZE_MB: int = 20

    # ── Computed properties ────────────────────────────────────
    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.APP_CORS_ORIGINS.split(",")]

    @property
    def is_development(self) -> bool:
        return self.APP_ENV.lower() == "development"

    @property
    def kafka_topics(self) -> List[str]:
        """All Kafka topics this app uses."""
        return [
            self.KAFKA_TOPIC_TELEMETRY,
            self.KAFKA_TOPIC_ALERTS,
            self.KAFKA_TOPIC_EQUIPMENT_EVENTS,
            self.KAFKA_TOPIC_RENTAL_EVENTS,
        ]


# Singleton — import this everywhere
settings = Settings()
