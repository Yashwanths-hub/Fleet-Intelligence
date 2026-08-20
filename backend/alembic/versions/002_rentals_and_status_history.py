"""002_rentals_and_status_history

Revision ID: 002
Revises: 001
Create Date: 2026-08-05 18:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create Enum for RentalStatus if not exists
    rental_status_enum = postgresql.ENUM(
        'PENDING_APPROVAL', 'APPROVED', 'ACTIVE', 'COMPLETED', 'CANCELLED', 'EXTENDED',
        name='rental_status_enum',
        create_type=False
    )
    op.execute("DO $$ BEGIN IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'rental_status_enum') THEN CREATE TYPE rental_status_enum AS ENUM ('PENDING_APPROVAL', 'APPROVED', 'ACTIVE', 'COMPLETED', 'CANCELLED', 'EXTENDED'); END IF; END $$;")

    # Add new columns to equipment table
    op.add_column('equipment', sa.Column('current_site_location', sa.String(length=255), nullable=True))
    op.add_column('equipment', sa.Column('current_customer_name', sa.String(length=255), nullable=True))
    op.add_column('equipment', sa.Column('current_rental_id', sa.UUID(), nullable=True))
    op.add_column('equipment', sa.Column('idle_hours', sa.Float(), nullable=True, server_default='0.0'))
    op.add_column('equipment', sa.Column('coolant_temp_c', sa.Float(), nullable=True))
    op.add_column('equipment', sa.Column('battery_volts', sa.Float(), nullable=True))
    op.drop_column('equipment', 'current_site_id')

    # Create rentals table
    op.create_table(
        'rentals',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('rental_code', sa.String(length=50), nullable=False),
        sa.Column('equipment_id', sa.UUID(), nullable=False),
        sa.Column('dealer_id', sa.UUID(), nullable=True),
        sa.Column('created_by_id', sa.UUID(), nullable=True),
        sa.Column('customer_name', sa.String(length=255), nullable=False),
        sa.Column('site_location', sa.String(length=255), nullable=False),
        sa.Column('start_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('status', rental_status_enum, nullable=False, server_default='PENDING_APPROVAL'),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['created_by_id'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['dealer_id'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['equipment_id'], ['equipment.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_rentals_rental_code'), 'rentals', ['rental_code'], unique=True)

    # Create equipment_status_history table
    op.create_table(
        'equipment_status_history',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('equipment_id', sa.UUID(), nullable=False),
        sa.Column('previous_status', sa.String(length=50), nullable=False),
        sa.Column('new_status', sa.String(length=50), nullable=False),
        sa.Column('changed_by_id', sa.UUID(), nullable=True),
        sa.Column('rental_id', sa.UUID(), nullable=True),
        sa.Column('reason', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['changed_by_id'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['equipment_id'], ['equipment.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['rental_id'], ['rentals.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_equipment_status_history_equipment_id'), 'equipment_status_history', ['equipment_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_equipment_status_history_equipment_id'), table_name='equipment_status_history')
    op.drop_table('equipment_status_history')
    op.drop_index(op.f('ix_rentals_rental_code'), table_name='rentals')
    op.drop_table('rentals')
    op.add_column('equipment', sa.Column('current_site_id', sa.UUID(), nullable=True))
    op.drop_column('equipment', 'battery_volts')
    op.drop_column('equipment', 'coolant_temp_c')
    op.drop_column('equipment', 'idle_hours')
    op.drop_column('equipment', 'current_rental_id')
    op.drop_column('equipment', 'current_customer_name')
    op.drop_column('equipment', 'current_site_location')
    
    rental_status_enum = postgresql.ENUM('PENDING_APPROVAL', 'APPROVED', 'ACTIVE', 'COMPLETED', 'CANCELLED', 'EXTENDED', name='rental_status_enum')
    rental_status_enum.drop(op.get_bind(), checkfirst=True)
