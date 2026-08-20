"""001 — Initial Users and Equipment Tables

This is the foundation migration for CAT SRIP.
Creates:
  - user_role_enum         PostgreSQL ENUM type
  - equipment_status_enum  PostgreSQL ENUM type
  - equipment_category_enum PostgreSQL ENUM type
  - users                  table
  - equipment              master table

Later migrations will add:
  002 — Sites, Dealers, FK wiring on Equipment
  003 — Rentals, Rental_Extension_Requests
  004 — Equipment_Telemetry (TimescaleDB hypertable)
  005 — Alerts, Notifications
  006 — Equipment_Damage_Reports, Equipment_QR_Logs
  007 — Demand_Forecast, Equipment_AI_Analysis

Revision ID: 001
Revises: None
Create Date: 2026-08-05
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# ── Revision identifiers ───────────────────────────────────
revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── ENUM types ─────────────────────────────────────────
    user_role_enum = postgresql.ENUM(
        "business_manager",
        "dealer",
        "field_operator",
        "analyst",
        "customer",
        name="user_role_enum",
        create_type=True,
    )
    user_role_enum.create(op.get_bind(), checkfirst=True)

    equipment_status_enum = postgresql.ENUM(
        "available",
        "reserved",
        "rented",
        "active",
        "idle",
        "needs_inspection",
        "maintenance",
        name="equipment_status_enum",
        create_type=True,
    )
    equipment_status_enum.create(op.get_bind(), checkfirst=True)

    equipment_category_enum = postgresql.ENUM(
        "excavator",
        "bulldozer",
        "wheel_loader",
        "motor_grader",
        "compactor",
        "articulated_truck",
        "mining_truck",
        "drilling_equipment",
        "skid_steer",
        "telehandler",
        "other",
        name="equipment_category_enum",
        create_type=True,
    )
    equipment_category_enum.create(op.get_bind(), checkfirst=True)

    # ── users ──────────────────────────────────────────────
    op.create_table(
        "users",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("first_name", sa.String(100), nullable=False),
        sa.Column("last_name", sa.String(100), nullable=False),
        sa.Column("phone", sa.String(30), nullable=True),
        sa.Column(
            "role",
            postgresql.ENUM(
                "business_manager", "dealer", "field_operator",
                "analyst", "customer",
                name="user_role_enum",
                create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("last_login", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    # ── equipment ──────────────────────────────────────────
    op.create_table(
        "equipment",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        # Identity
        sa.Column("cat_serial_number", sa.String(50), nullable=False),
        sa.Column("model", sa.String(100), nullable=False),
        sa.Column(
            "category",
            postgresql.ENUM(
                "excavator", "bulldozer", "wheel_loader", "motor_grader",
                "compactor", "articulated_truck", "mining_truck",
                "drilling_equipment", "skid_steer", "telehandler", "other",
                name="equipment_category_enum",
                create_type=False,
            ),
            nullable=False,
        ),
        sa.Column("year_manufactured", sa.Integer(), nullable=True),
        # Status
        sa.Column(
            "status",
            postgresql.ENUM(
                "available", "reserved", "rented", "active",
                "idle", "needs_inspection", "maintenance",
                name="equipment_status_enum",
                create_type=False,
            ),
            nullable=False,
            server_default="available",
        ),
        # Location / Assignment (FKs added in migration 002)
        sa.Column("current_site_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("current_dealer_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("current_operator_id", postgresql.UUID(as_uuid=True), nullable=True),
        # Live telemetry cache
        sa.Column("fuel_level", sa.Float(), nullable=True),
        sa.Column("engine_hours", sa.Float(), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("last_telemetry_at", sa.DateTime(timezone=True), nullable=True),
        # Health / maintenance
        sa.Column("health_score", sa.Float(), nullable=True),
        sa.Column("next_maintenance_due_hours", sa.Float(), nullable=True),
        sa.Column("last_maintenance_at", sa.DateTime(timezone=True), nullable=True),
        # Operations
        sa.Column("qr_code_url", sa.String(500), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("notes", sa.Text(), nullable=True),
        # Audit
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
    )
    op.create_index(
        "ix_equipment_cat_serial_number", "equipment", ["cat_serial_number"], unique=True
    )
    op.create_index("ix_equipment_status", "equipment", ["status"])


def downgrade() -> None:
    # Drop tables
    op.drop_table("equipment")
    op.drop_table("users")

    # Drop ENUM types
    op.execute("DROP TYPE IF EXISTS equipment_category_enum")
    op.execute("DROP TYPE IF EXISTS equipment_status_enum")
    op.execute("DROP TYPE IF EXISTS user_role_enum")
