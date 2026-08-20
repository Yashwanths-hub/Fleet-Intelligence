"""005_phase4_health_and_weather

Revision ID: 005
Revises: 004
Create Date: 2026-08-05 19:10:30.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '005'
down_revision: Union[str, None] = '004'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Enum
    op.execute("DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'health_band_enum') THEN CREATE TYPE health_band_enum AS ENUM ('EXCELLENT', 'NEEDS_MAINTENANCE', 'CRITICAL'); END IF; END $$;")
    health_band_enum = postgresql.ENUM('EXCELLENT', 'NEEDS_MAINTENANCE', 'CRITICAL', name='health_band_enum', create_type=False)

    # 2. Table: equipment_health_history
    op.create_table(
        'equipment_health_history',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('equipment_id', sa.UUID(), nullable=False),
        sa.Column('health_score', sa.Float(), nullable=False),
        sa.Column('health_band', health_band_enum, nullable=False),
        sa.Column('coolant_temp_c', sa.Float(), nullable=True),
        sa.Column('idle_ratio', sa.Float(), nullable=True),
        sa.Column('fault_code_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('penalty_breakdown', sa.Text(), nullable=True),
        sa.Column('computed_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['equipment_id'], ['equipment.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_equipment_health_history_equipment_id'), 'equipment_health_history', ['equipment_id'], unique=False)
    op.create_index(op.f('ix_equipment_health_history_computed_at'), 'equipment_health_history', ['computed_at'], unique=False)

    # 3. Table: weather_history
    op.create_table(
        'weather_history',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('site_location', sa.String(length=255), nullable=False),
        sa.Column('latitude', sa.Float(), nullable=False),
        sa.Column('longitude', sa.Float(), nullable=False),
        sa.Column('weather_main', sa.String(length=100), nullable=False),
        sa.Column('description', sa.String(length=255), nullable=False),
        sa.Column('temp_c', sa.Float(), nullable=False),
        sa.Column('rain_mm_3h', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('forecast_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_weather_history_site_location'), 'weather_history', ['site_location'], unique=False)

    # 4. Table: rental_extension_recommendations
    op.create_table(
        'rental_extension_recommendations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('rental_id', sa.UUID(), nullable=False),
        sa.Column('recommended_extension_days', sa.Integer(), nullable=False),
        sa.Column('reason', sa.Text(), nullable=False),
        sa.Column('rain_days_predicted', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('estimated_productivity_loss_percent', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('is_dismissed', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['rental_id'], ['rentals.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_rental_extension_recommendations_rental_id'), 'rental_extension_recommendations', ['rental_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_rental_extension_recommendations_rental_id'), table_name='rental_extension_recommendations')
    op.drop_table('rental_extension_recommendations')
    op.drop_index(op.f('ix_weather_history_site_location'), table_name='weather_history')
    op.drop_table('weather_history')
    op.drop_index(op.f('ix_equipment_health_history_computed_at'), table_name='equipment_health_history')
    op.drop_index(op.f('ix_equipment_health_history_equipment_id'), table_name='equipment_health_history')
    op.drop_table('equipment_health_history')
