"""
Phase 4 ORM Models — Equipment Health History, Weather History, Rental Extensions
"""
import enum
from datetime import datetime, timezone
import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Column, String, DateTime, ForeignKey, Text, Float, Integer, Boolean, Enum as SQLEnum, Uuid as UUID
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.equipment import Equipment
    from app.models.rental import Rental


class HealthBand(str, enum.Enum):
    EXCELLENT = "EXCELLENT"             # 85 - 100
    NEEDS_MAINTENANCE = "NEEDS_MAINTENANCE" # 50 - 84
    CRITICAL = "CRITICAL"               # 0 - 49


class EquipmentHealthHistory(Base):
    __tablename__ = "equipment_health_history"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    equipment_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("equipment.id", ondelete="CASCADE"), nullable=False, index=True
    )
    health_score: Mapped[float] = mapped_column(Float, nullable=False)
    health_band: Mapped[HealthBand] = mapped_column(
        SQLEnum(HealthBand, name="health_band_enum", values_callable=lambda obj: [e.value for e in obj]),
        nullable=False,
    )

    coolant_temp_c: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    idle_ratio: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    fault_code_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    penalty_breakdown: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    computed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True
    )

    equipment: Mapped["Equipment"] = relationship("Equipment")


class WeatherHistory(Base):
    __tablename__ = "weather_history"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    site_location: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)

    weather_main: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    temp_c: Mapped[float] = mapped_column(Float, nullable=False)
    rain_mm_3h: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    forecast_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class RentalExtensionRecommendation(Base):
    __tablename__ = "rental_extension_recommendations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    rental_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rentals.id", ondelete="CASCADE"), nullable=False, index=True
    )

    recommended_extension_days: Mapped[int] = mapped_column(Integer, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    rain_days_predicted: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    estimated_productivity_loss_percent: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_dismissed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    rental: Mapped["Rental"] = relationship("Rental")
