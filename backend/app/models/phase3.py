"""
Geofence, Notification & Damage Report Models — CAT SRIP
"""
import enum
from datetime import datetime, timezone
import uuid
from typing import TYPE_CHECKING, Optional, List

from sqlalchemy import (
    Column, String, DateTime, ForeignKey, Text, Float, Integer, Boolean, Enum as SQLEnum, Uuid as UUID, JSON
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.equipment import Equipment
    from app.models.user import User, UserRole
    from app.models.rental import Rental


class NotificationCategory(str, enum.Enum):
    GEOFENCE_BREACH = "GEOFENCE_BREACH"
    MAINTENANCE_DUE = "MAINTENANCE_DUE"
    FUEL_THEFT = "FUEL_THEFT"
    UNAUTHORIZED_MOVEMENT = "UNAUTHORIZED_MOVEMENT"
    DAMAGE_REPORTED = "DAMAGE_REPORTED"
    MACHINE_OFFLINE = "MACHINE_OFFLINE"
    RENTAL_ENDING = "RENTAL_ENDING"
    FORECAST_READY = "FORECAST_READY"


class NotificationSeverity(str, enum.Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


class DamageSeverity(str, enum.Enum):
    MINOR = "MINOR"
    MEDIUM = "MEDIUM"
    CRITICAL = "CRITICAL"


class Site(Base):
    __tablename__ = "sites"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    location_name: Mapped[str] = mapped_column(String(255), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    geofences: Mapped[List["EquipmentGeofence"]] = relationship("EquipmentGeofence", back_populates="site")


class EquipmentGeofence(Base):
    __tablename__ = "equipment_geofences"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    site_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sites.id", ondelete="CASCADE"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Polygon JSON format: [{"lat": 19.0760, "lng": 72.8777}, ...]
    polygon_coordinates: Mapped[dict] = mapped_column(JSON, nullable=False)
    buffer_meters: Mapped[float] = mapped_column(Float, default=15.0, nullable=False)
    consecutive_breach_threshold: Mapped[int] = mapped_column(Integer, default=3, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    site: Mapped[Optional["Site"]] = relationship("Site", back_populates="geofences")


class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True
    )
    target_role: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    
    category: Mapped[NotificationCategory] = mapped_column(
        SQLEnum(NotificationCategory, name="notification_category_enum", values_callable=lambda obj: [e.value for e in obj]),
        nullable=False,
    )
    severity: Mapped[NotificationSeverity] = mapped_column(
        SQLEnum(NotificationSeverity, name="notification_severity_enum", values_callable=lambda obj: [e.value for e in obj]),
        default=NotificationSeverity.INFO,
        nullable=False,
    )

    equipment_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("equipment.id", ondelete="SET NULL"), nullable=True
    )
    rental_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rentals.id", ondelete="SET NULL"), nullable=True
    )

    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True
    )

    user: Mapped[Optional["User"]] = relationship("User")
    equipment: Mapped[Optional["Equipment"]] = relationship("Equipment")


class EquipmentDamageReport(Base):
    __tablename__ = "equipment_damage_reports"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    equipment_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("equipment.id", ondelete="CASCADE"), nullable=False, index=True
    )
    operator_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    rental_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("rentals.id", ondelete="SET NULL"), nullable=True
    )

    severity: Mapped[DamageSeverity] = mapped_column(
        SQLEnum(DamageSeverity, name="damage_severity_enum", values_callable=lambda obj: [e.value for e in obj]),
        nullable=False,
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    photo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    equipment: Mapped["Equipment"] = relationship("Equipment")
    operator: Mapped["User"] = relationship("User")
    rental: Mapped[Optional["Rental"]] = relationship("Rental")
