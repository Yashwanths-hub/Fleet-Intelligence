"""
Equipment Master Endpoints — CAT SRIP
Role-guarded: Create/Edit/Delete restricted to business_manager.
"""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.auth import get_current_user, require_roles
from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.equipment import Equipment, EquipmentStatus, EquipmentCategory
from app.models.rental import EquipmentStatusHistory
from app.schemas.equipment import (
    EquipmentCreate, EquipmentResponse, EquipmentUpdate, EquipmentStatusHistoryResponse
)

router = APIRouter(prefix="/equipment", tags=["Equipment"])


@router.get("", response_model=List[EquipmentResponse])
def list_equipment(
    status_filter: Optional[EquipmentStatus] = Query(None, alias="status"),
    category_filter: Optional[EquipmentCategory] = Query(None, alias="category"),
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all equipment with optional filters."""
    query = select(Equipment).where(Equipment.is_active == True)

    if status_filter:
        query = query.where(Equipment.status == status_filter)
    if category_filter:
        query = query.where(Equipment.category == category_filter)
    if search:
        search_fmt = f"%{search}%"
        query = query.where(
            (Equipment.cat_serial_number.ilike(search_fmt)) |
            (Equipment.model.ilike(search_fmt)) |
            (Equipment.current_customer_name.ilike(search_fmt)) |
            (Equipment.current_site_location.ilike(search_fmt))
        )

    query = query.order_by(Equipment.cat_serial_number)
    results = db.execute(query).scalars().all()
    return results


@router.post(
    "",
    response_model=EquipmentResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.BUSINESS_MANAGER))],
)
def create_equipment(
    data: EquipmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new machine in Equipment Master (business_manager only)."""
    # Check duplicate serial number
    existing = db.execute(
        select(Equipment).where(Equipment.cat_serial_number == data.cat_serial_number)
    ).scalar_one_or_none()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Equipment with serial number '{data.cat_serial_number}' already exists.",
        )

    equipment = Equipment(
        cat_serial_number=data.cat_serial_number,
        model=data.model,
        category=data.category,
        year_manufactured=data.year_manufactured,
        notes=data.notes,
        fuel_level=data.fuel_level if data.fuel_level is not None else 100.0,
        engine_hours=data.engine_hours if data.engine_hours is not None else 0.0,
        idle_hours=data.idle_hours if data.idle_hours is not None else 0.0,
        health_score=data.health_score if data.health_score is not None else 100.0,
        latitude=data.latitude,
        longitude=data.longitude,
        status=EquipmentStatus.AVAILABLE,
        is_active=True,
    )
    db.add(equipment)
    db.flush()

    # Log initial status history
    history = EquipmentStatusHistory(
        equipment_id=equipment.id,
        previous_status="NEW",
        new_status=EquipmentStatus.AVAILABLE.value,
        changed_by_id=current_user.id,
        reason="Equipment created in system",
    )
    db.add(history)
    db.commit()
    db.refresh(equipment)
    return equipment


@router.get("/{equipment_id}", response_model=EquipmentResponse)
def get_equipment_detail(
    equipment_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get detailed information for a single equipment entity."""
    equipment = db.execute(
        select(Equipment).where(Equipment.id == equipment_id, Equipment.is_active == True)
    ).scalar_one_or_none()

    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")
    return equipment


@router.get("/{equipment_id}/history", response_model=List[EquipmentStatusHistoryResponse])
def get_equipment_history(
    equipment_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get full status transition audit trail for equipment."""
    history = db.execute(
        select(EquipmentStatusHistory)
        .where(EquipmentStatusHistory.equipment_id == equipment_id)
        .order_by(EquipmentStatusHistory.created_at.desc())
    ).scalars().all()
    return history


@router.patch(
    "/{equipment_id}",
    response_model=EquipmentResponse,
    dependencies=[Depends(require_roles(UserRole.BUSINESS_MANAGER, UserRole.DEALER))],
)
def update_equipment(
    equipment_id: UUID,
    data: EquipmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update equipment parameters (business_manager only)."""
    equipment = db.execute(
        select(Equipment).where(Equipment.id == equipment_id, Equipment.is_active == True)
    ).scalar_one_or_none()

    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")

    old_status = equipment.status
    update_dict = data.model_dump(exclude_unset=True)

    for field, value in update_dict.items():
        setattr(equipment, field, value)

    if "status" in update_dict and update_dict["status"] != old_status:
        history = EquipmentStatusHistory(
            equipment_id=equipment.id,
            previous_status=old_status.value if hasattr(old_status, 'value') else str(old_status),
            new_status=equipment.status.value if hasattr(equipment.status, 'value') else str(equipment.status),
            changed_by_id=current_user.id,
            reason="Manual status update by Business Manager",
        )
        db.add(history)

    db.commit()
    db.refresh(equipment)
    return equipment


@router.delete(
    "/{equipment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(UserRole.BUSINESS_MANAGER))],
)
def delete_equipment(
    equipment_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Soft delete equipment (business_manager only)."""
    equipment = db.execute(
        select(Equipment).where(Equipment.id == equipment_id, Equipment.is_active == True)
    ).scalar_one_or_none()

    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")

    equipment.is_active = False
    db.commit()
    return None
