"""006_phase5_ml_and_customer_portal

Revision ID: 006
Revises: 005
Create Date: 2026-08-05 19:53:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '006'
down_revision: Union[str, None] = '005'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Enum
    op.execute("DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'customer_registration_status_enum') THEN CREATE TYPE customer_registration_status_enum AS ENUM ('PENDING_VERIFICATION', 'VERIFIED', 'PENDING_ACCOUNT', 'ACCOUNT_CREATED'); END IF; END $$;")
    cust_reg_enum = postgresql.ENUM('PENDING_VERIFICATION', 'VERIFIED', 'PENDING_ACCOUNT', 'ACCOUNT_CREATED', name='customer_registration_status_enum', create_type=False)

    # 2. Table: equipment_ai_analysis
    op.create_table(
        'equipment_ai_analysis',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('equipment_id', sa.UUID(), nullable=False),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.Column('health_score', sa.Float(), nullable=False),
        sa.Column('anomaly_score', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('is_anomaly', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('anomaly_type', sa.String(length=100), nullable=False, server_default='NONE'),
        sa.Column('maintenance_risk', sa.String(length=50), nullable=False, server_default='LOW'),
        sa.Column('utilization_category', sa.String(length=50), nullable=False, server_default='GOOD'),
        sa.Column('confidence', sa.Float(), nullable=False, server_default='0.95'),
        sa.Column('recommendation', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['equipment_id'], ['equipment.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_equipment_ai_analysis_equipment_id'), 'equipment_ai_analysis', ['equipment_id'], unique=False)
    op.create_index(op.f('ix_equipment_ai_analysis_timestamp'), 'equipment_ai_analysis', ['timestamp'], unique=False)

    # 3. Table: customer_profiles
    op.create_table(
        'customer_profiles',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=True),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('company_name', sa.String(length=255), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('mobile', sa.String(length=50), nullable=False),
        sa.Column('status', cust_reg_enum, nullable=False, server_default='PENDING_VERIFICATION'),
        sa.Column('otp_code', sa.String(length=20), nullable=False, server_default='123456'),
        sa.Column('otp_expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_customer_profiles_email'), 'customer_profiles', ['email'], unique=True)
    op.create_index(op.f('ix_customer_profiles_user_id'), 'customer_profiles', ['user_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_customer_profiles_user_id'), table_name='customer_profiles')
    op.drop_index(op.f('ix_customer_profiles_email'), table_name='customer_profiles')
    op.drop_table('customer_profiles')
    op.drop_index(op.f('ix_equipment_ai_analysis_timestamp'), table_name='equipment_ai_analysis')
    op.drop_index(op.f('ix_equipment_ai_analysis_equipment_id'), table_name='equipment_ai_analysis')
    op.drop_table('equipment_ai_analysis')
