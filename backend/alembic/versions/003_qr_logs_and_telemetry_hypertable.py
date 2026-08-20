"""003_qr_logs_and_telemetry_hypertable

Revision ID: 003
Revises: 002
Create Date: 2026-08-05 18:48:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '003'
down_revision: Union[str, None] = '002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create QR scan type enum safely
    qr_scan_type_enum = postgresql.ENUM(
        'CHECK_IN', 'CHECK_OUT',
        name='qr_scan_type_enum',
        create_type=False
    )
    op.execute("DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'qr_scan_type_enum') THEN CREATE TYPE qr_scan_type_enum AS ENUM ('CHECK_IN', 'CHECK_OUT'); END IF; END $$;")

    # 2. Create equipment_qr_logs table
    op.create_table(
        'equipment_qr_logs',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('equipment_id', sa.UUID(), nullable=False),
        sa.Column('operator_id', sa.UUID(), nullable=False),
        sa.Column('rental_id', sa.UUID(), nullable=True),
        sa.Column('scan_type', qr_scan_type_enum, nullable=False),
        sa.Column('latitude', sa.Float(), nullable=True),
        sa.Column('longitude', sa.Float(), nullable=True),
        sa.Column('engine_hours_at_scan', sa.Float(), nullable=True),
        sa.Column('fuel_level_at_scan', sa.Float(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('scanned_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['equipment_id'], ['equipment.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['operator_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['rental_id'], ['rentals.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_equipment_qr_logs_equipment_id'), 'equipment_qr_logs', ['equipment_id'], unique=False)

    # 3. Create equipment_telemetry table
    op.create_table(
        'equipment_telemetry',
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('equipment_id', sa.UUID(), nullable=False),
        sa.Column('latitude', sa.Float(), nullable=True),
        sa.Column('longitude', sa.Float(), nullable=True),
        sa.Column('speed_kmh', sa.Float(), nullable=True),
        sa.Column('fuel_level', sa.Float(), nullable=True),
        sa.Column('rpm', sa.Float(), nullable=True),
        sa.Column('engine_hours', sa.Float(), nullable=True),
        sa.Column('idle_hours', sa.Float(), nullable=True),
        sa.Column('coolant_temp_c', sa.Float(), nullable=True),
        sa.Column('battery_volts', sa.Float(), nullable=True),
        sa.Column('fault_codes', sa.String(length=255), nullable=True),
        sa.ForeignKeyConstraint(['equipment_id'], ['equipment.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('timestamp', 'equipment_id')
    )
    op.create_index('ix_telemetry_eq_time', 'equipment_telemetry', ['equipment_id', 'timestamp'], unique=False)

    # 4. Convert equipment_telemetry into TimescaleDB Hypertable
    op.execute("SELECT create_hypertable('equipment_telemetry', 'timestamp', if_not_exists => TRUE);")


def downgrade() -> None:
    op.drop_index('ix_telemetry_eq_time', table_name='equipment_telemetry')
    op.drop_table('equipment_telemetry')
    op.drop_index(op.f('ix_equipment_qr_logs_equipment_id'), table_name='equipment_qr_logs')
    op.drop_table('equipment_qr_logs')
    
    qr_scan_type_enum = postgresql.ENUM('CHECK_IN', 'CHECK_OUT', name='qr_scan_type_enum')
    qr_scan_type_enum.drop(op.get_bind(), checkfirst=True)
