"""
CAT SRIP — Equipment Master Model
Single source of truth for every rented machine's state.

Status lifecycle (explicit state machine — not a free-text field):
    Available → Reserved → Rented → Active → Idle
               → Needs Inspection → Maintenance → Available

This model is the root entity. Telemetry, rentals, damage reports, etc.
all foreign-key back to Equipment.id (added in later migration phases).
"""
import enum
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean, DateTime, Enum, Float, Integer,
    String, Text, Uuid as UUID, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDMixin


class EquipmentStatus(str, enum.Enum):
    """
    Explicit state machine for equipment lifecycle.
    Transitions are enforced at the service layer — not in this model.

    Available       → Reserved, Maintenance
    Reserved        → Rented, Available (cancellation)
    Rented          → Active
    Active          → Idle, Needs Inspection
    Idle            → Active, Needs Inspection
    Needs Inspection → Maintenance, Available (passed inspection)
    Maintenance     → Available
    """
    AVAILABLE = "available"
    RESERVED = "reserved"
    RENTED = "rented"
    ACTIVE = "active"           # Checked in / on-site
    IDLE = "idle"               # Checked out but not returned (idle hours accruing)
    NEEDS_INSPECTION = "needs_inspection"
    MAINTENANCE = "maintenance"


class EquipmentCategory(str, enum.Enum):
    """Machine categories for demand forecasting and reporting."""
    EXCAVATOR = "excavator"
    BULLDOZER = "bulldozer"
    WHEEL_LOADER = "wheel_loader"
    MOTOR_GRADER = "motor_grader"
    COMPACTOR = "compactor"
    ARTICULATED_TRUCK = "articulated_truck"
    MINING_TRUCK = "mining_truck"
    DRILLING_EQUIPMENT = "drilling_equipment"
    SKID_STEER = "skid_steer"
    TELEHANDLER = "telehandler"
    OTHER = "other"


class Equipment(UUIDMixin, TimestampMixin, Base):
    """
    Equipment master record — the single source of truth for machine state.
    Every other entity (Rental, Telemetry, DamageReport, etc.) references this.
    """
    __tablename__ = "equipment"

    # ── Identity ───────────────────────────────────────────────
    cat_serial_number: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True,
        comment="CAT factory serial number (globally unique)"
    )
    model: Mapped[str] = mapped_column(
        String(100), nullable=False,
        comment="Human-readable model name, e.g. 'CAT 320 Excavator'"
    )
    category: Mapped[EquipmentCategory] = mapped_column(
        Enum(EquipmentCategory, name="equipment_category_enum", values_callable=lambda obj: [e.value for e in obj]),
        nullable=False,
    )
    year_manufactured: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # ── Status (state machine) ─────────────────────────────────
    status: Mapped[EquipmentStatus] = mapped_column(
        Enum(EquipmentStatus, name="equipment_status_enum", values_callable=lambda obj: [e.value for e in obj]),
        nullable=False,
        default=EquipmentStatus.AVAILABLE,
        index=True,
    )

    # ── Location / Rental Linkage ──────────────────────────────
    current_site_location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    current_customer_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    current_dealer_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    current_operator_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    current_rental_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    # ── Live Telemetry Cache ───────────────────────────────────
    fuel_level: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True,
        comment="Last known fuel level (0.0–100.0 %)"
    )
    engine_hours: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True,
        comment="Cumulative engine hours"
    )
    idle_hours: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True, default=0.0,
        comment="Cumulative idle hours"
    )
    coolant_temp_c: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    battery_volts: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    last_telemetry_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # ── Health & Predictive Maintenance ───────────────────────
    health_score: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True, default=100.0,
        comment="Computed 0–100 health score."
    )
    next_maintenance_due_hours: Mapped[Optional[float]] = mapped_column(
        Float, nullable=True
    )
    last_maintenance_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # ── QR & Operations ───────────────────────────────────────
    qr_code_url: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True,
        comment="URL/path to QR code image for check-in/check-out"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False,
        comment="Soft-delete flag. Inactive machines excluded from fleet counts."
    )
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # ── Relationships ─────────────────────────────────────────
    rentals: Mapped[list["Rental"]] = relationship(
        "Rental", back_populates="equipment", cascade="all, delete-orphan"
    )
    status_history: Mapped[list["EquipmentStatusHistory"]] = relationship(
        "EquipmentStatusHistory", back_populates="equipment", cascade="all, delete-orphan",
        order_by="desc(EquipmentStatusHistory.created_at)"
    )

    def __repr__(self) -> str:
        return (
            f"<Equipment serial={self.cat_serial_number} "
            f"model={self.model} status={self.status}>"
        )
