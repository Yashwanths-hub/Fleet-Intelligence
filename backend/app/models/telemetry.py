"""
QR Log & Telemetry TimescaleDB Models — CAT SRIP
"""
import enum
from datetime import datetime, timezone
import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    Column, String, DateTime, ForeignKey, Text, Float, Enum as SQLEnum, Index, Uuid as UUID, JSON
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.equipment import Equipment
    from app.models.user import User
    from app.models.rental import Rental


class QRScanType(str, enum.Enum):
    CHECK_IN = "CHECK_IN"
    CHECK_OUT = "CHECK_OUT"


class EquipmentQRLog(Base):
    __tablename__ = "equipment_qr_logs"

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

    scan_type: Mapped[QRScanType] = mapped_column(
        SQLEnum(QRScanType, name="qr_scan_type_enum", values_callable=lambda obj: [e.value for e in obj]),
        nullable=False,
    )
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    engine_hours_at_scan: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    fuel_level_at_scan: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    scanned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    equipment: Mapped["Equipment"] = relationship("Equipment")
    operator: Mapped["User"] = relationship("User")
    rental: Mapped[Optional["Rental"]] = relationship("Rental")


class EquipmentTelemetry(Base):
    """
    Time-series Telemetry table converted into TimescaleDB hypertable.
    Composite primary key: (timestamp, equipment_id).
    """
    __tablename__ = "equipment_telemetry"

    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), primary_key=True, default=lambda: datetime.now(timezone.utc)
    )
    equipment_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("equipment.id", ondelete="CASCADE"), primary_key=True
    )

    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    speed_kmh: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    fuel_level: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    rpm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    engine_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    idle_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    coolant_temp_c: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    battery_volts: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    fault_codes: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    __table_args__ = (
        Index("ix_telemetry_eq_time", "equipment_id", "timestamp"),
    )
