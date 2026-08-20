"""
CAT SRIP — User Model
Roles: business_manager | dealer | field_operator | analyst | customer
The `customer` role is scaffolded now for Add-on Module 1 but unused in Phase 1.
"""
import enum
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum, String, Uuid as UUID, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDMixin


class UserRole(str, enum.Enum):
    """
    RBAC roles.
    - business_manager: Fleet owner / rental approver / KPI consumer
    - dealer: CAT equipment dealer managing fleet and logistics
    - field_operator: On-site machine operator (mobile-first, QR-heavy)
    - analyst: Data/ops analyst with full read access and forecasting tools
    - customer: External customer portal (Add-on Module 1 — Phase 2+)
    """
    BUSINESS_MANAGER = "business_manager"
    DEALER = "dealer"
    FIELD_OPERATOR = "field_operator"
    ANALYST = "analyst"
    CUSTOMER = "customer"


class User(UUIDMixin, TimestampMixin, Base):
    """System users with role-based access control."""
    __tablename__ = "users"

    # Identity
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    # Profile
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)

    # RBAC
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role_enum", values_callable=lambda obj: [e.value for e in obj]),
        nullable=False,
    )

    # State
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    last_login: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email} role={self.role}>"

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"
