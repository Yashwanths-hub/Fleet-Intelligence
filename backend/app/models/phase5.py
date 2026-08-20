"""
Phase 5 & Add-on Module 1 ORM Models — Equipment AI Analysis, Customer Profile, Reports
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
    from app.models.user import User
    from app.models.rental import Rental


class CustomerRegistrationStatus(str, enum.Enum):
    PENDING_VERIFICATION = "PENDING_VERIFICATION"
    VERIFIED = "VERIFIED"
    PENDING_ACCOUNT = "PENDING_ACCOUNT"
    ACCOUNT_CREATED = "ACCOUNT_CREATED"


class EquipmentAIAnalysis(Base):
    __tablename__ = "equipment_ai_analysis"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    equipment_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("equipment.id", ondelete="CASCADE"), nullable=False, index=True
    )
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True
    )

    health_score: Mapped[float] = mapped_column(Float, nullable=False)
    anomaly_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_anomaly: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    anomaly_type: Mapped[str] = mapped_column(String(100), default="NONE", nullable=False)
    
    maintenance_risk: Mapped[str] = mapped_column(String(50), default="LOW", nullable=False)
    utilization_category: Mapped[str] = mapped_column(String(50), default="GOOD", nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.95, nullable=False)
    recommendation: Mapped[str] = mapped_column(Text, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    equipment: Mapped["Equipment"] = relationship("Equipment")


class CustomerProfile(Base):
    __tablename__ = "customer_profiles"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    company_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    mobile: Mapped[str] = mapped_column(String(50), nullable=False)

    status: Mapped[CustomerRegistrationStatus] = mapped_column(
        SQLEnum(CustomerRegistrationStatus, name="customer_registration_status_enum", values_callable=lambda obj: [e.value for e in obj]),
        default=CustomerRegistrationStatus.PENDING_VERIFICATION,
        nullable=False,
    )
    otp_code: Mapped[str] = mapped_column(String(20), default="123456", nullable=False)
    otp_expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    user: Mapped[Optional["User"]] = relationship("User")
