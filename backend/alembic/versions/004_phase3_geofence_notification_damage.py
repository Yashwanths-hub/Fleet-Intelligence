"""004_phase3_geofence_notification_damage

Revision ID: 004
Revises: 003
Create Date: 2026-08-05 18:56:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '004'
down_revision: Union[str, None] = '003'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Enums
    notification_cat_enum = postgresql.ENUM(
        'GEOFENCE_BREACH', 'MAINTENANCE_DUE', 'FUEL_THEFT', 'UNAUTHORIZED_MOVEMENT',
        'DAMAGE_REPORTED', 'MACHINE_OFFLINE', 'RENTAL_ENDING', 'FORECAST_READY',
        name='notification_category_enum', create_type=False
    )
    op.execute("DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'notification_category_enum') THEN CREATE TYPE notification_category_enum AS ENUM ('GEOFENCE_BREACH', 'MAINTENANCE_DUE', 'FUEL_THEFT', 'UNAUTHORIZED_MOVEMENT', 'DAMAGE_REPORTED', 'MACHINE_OFFLINE', 'RENTAL_ENDING', 'FORECAST_READY'); END IF; END $$;")

    notification_sev_enum = postgresql.ENUM(
        'INFO', 'WARNING', 'CRITICAL',
        name='notification_severity_enum', create_type=False
    )
    op.execute("DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'notification_severity_enum') THEN CREATE TYPE notification_severity_enum AS ENUM ('INFO', 'WARNING', 'CRITICAL'); END IF; END $$;")

    damage_sev_enum = postgresql.ENUM(
        'MINOR', 'MEDIUM', 'CRITICAL',
        name='damage_severity_enum', create_type=False
    )
    op.execute("DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'damage_severity_enum') THEN CREATE TYPE damage_severity_enum AS ENUM ('MINOR', 'MEDIUM', 'CRITICAL'); END IF; END $$;")

    # 2. Table: sites
    op.create_table(
        'sites',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('location_name', sa.String(length=255), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    # 3. Table: equipment_geofences
    op.create_table(
        'equipment_geofences',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('site_id', sa.UUID(), nullable=True),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('polygon_coordinates', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('buffer_meters', sa.Float(), nullable=False, server_default='15.0'),
        sa.Column('consecutive_breach_threshold', sa.Integer(), nullable=False, server_default='3'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['site_id'], ['sites.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )

    # 4. Table: notifications
    op.create_table(
        'notifications',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=True),
        sa.Column('target_role', sa.String(length=50), nullable=True),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('category', notification_cat_enum, nullable=False),
        sa.Column('severity', notification_sev_enum, nullable=False, server_default='INFO'),
        sa.Column('equipment_id', sa.UUID(), nullable=True),
        sa.Column('rental_id', sa.UUID(), nullable=True),
        sa.Column('is_read', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['equipment_id'], ['equipment.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['rental_id'], ['rentals.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_notifications_user_id'), 'notifications', ['user_id'], unique=False)
    op.create_index(op.f('ix_notifications_created_at'), 'notifications', ['created_at'], unique=False)

    # 5. Table: equipment_damage_reports
    op.create_table(
        'equipment_damage_reports',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('equipment_id', sa.UUID(), nullable=False),
        sa.Column('operator_id', sa.UUID(), nullable=False),
        sa.Column('rental_id', sa.UUID(), nullable=True),
        sa.Column('severity', damage_sev_enum, nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('photo_url', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['equipment_id'], ['equipment.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['operator_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['rental_id'], ['rentals.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_equipment_damage_reports_equipment_id'), 'equipment_damage_reports', ['equipment_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_equipment_damage_reports_equipment_id'), table_name='equipment_damage_reports')
    op.drop_table('equipment_damage_reports')
    op.drop_index(op.f('ix_notifications_created_at'), table_name='notifications')
    op.drop_index(op.f('ix_notifications_user_id'), table_name='notifications')
    op.drop_table('notifications')
    op.drop_table('equipment_geofences')
    op.drop_table('sites')
