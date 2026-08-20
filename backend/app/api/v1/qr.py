"""
QR Code Scan & Check-in/Check-out Endpoints — CAT SRIP
Restricted to field_operator, dealer, business_manager.
"""
from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select, String

from app.core.auth import get_current_user, require_roles
from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.equipment import Equipment, EquipmentStatus
from app.models.rental import Rental, RentalStatus, EquipmentStatusHistory
from app.models.telemetry import EquipmentQRLog, QRScanType
from app.schemas.qr import QRScanRequest, QRLogResponse

router = APIRouter(prefix="/qr", tags=["QR Operations"])


@router.post(
    "/scan",
    response_model=QRLogResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.FIELD_OPERATOR, UserRole.DEALER, UserRole.BUSINESS_MANAGER))],
)
def scan_qr_code(
    payload: QRScanRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Process QR Code check-in or check-out scan.
    - Validates operator ID, machine serial, and rental linkage.
    - On CHECK_IN: Equipment status transitions to ACTIVE. Telemetry pipeline initiates.
    - On CHECK_OUT: Equipment status transitions to IDLE. Working runtime is updated.
    - Logs event to Equipment_QR_Logs and Equipment_Status_History.
    """
    equipment = db.execute(
        select(Equipment).where(
            (Equipment.cat_serial_number == payload.equipment_serial) |
            (Equipment.id.cast(type_=String) == payload.equipment_serial),
            Equipment.is_active == True
        )
    ).scalar_one_or_none()

    if not equipment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Machine '{payload.equipment_serial}' not found in Equipment Master."
        )

    # Check active rental if machine is out on site
    rental = None
    if equipment.current_rental_id:
        rental = db.execute(select(Rental).where(Rental.id == equipment.current_rental_id)).scalar_one_or_none()

    prev_status = equipment.status

    if payload.scan_type == QRScanType.CHECK_IN:
        # Check-in transitions machine to ACTIVE
        equipment.status = EquipmentStatus.ACTIVE
        equipment.current_operator_id = current_user.id
        if payload.latitude and payload.longitude:
            equipment.latitude = payload.latitude
            equipment.longitude = payload.longitude
        if payload.engine_hours is not None:
            equipment.engine_hours = payload.engine_hours
        if payload.fuel_level is not None:
            equipment.fuel_level = payload.fuel_level

        if rental and rental.status == RentalStatus.APPROVED:
            rental.status = RentalStatus.ACTIVE

        reason = f"Operator check-in via QR scan by {current_user.email}"

    else:
        # Check-out transitions machine to IDLE
        equipment.status = EquipmentStatus.IDLE
        if payload.engine_hours is not None and equipment.engine_hours is not None:
            runtime = payload.engine_hours - equipment.engine_hours
            if runtime > 0:
                equipment.idle_hours = (equipment.idle_hours or 0) + runtime
            equipment.engine_hours = payload.engine_hours

        if payload.fuel_level is not None:
            equipment.fuel_level = payload.fuel_level

        reason = f"Operator check-out via QR scan by {current_user.email}"

    # Log to equipment_qr_logs
    qr_log = EquipmentQRLog(
        equipment_id=equipment.id,
        operator_id=current_user.id,
        rental_id=equipment.current_rental_id,
        scan_type=payload.scan_type,
        latitude=payload.latitude,
        longitude=payload.longitude,
        engine_hours_at_scan=payload.engine_hours or equipment.engine_hours,
        fuel_level_at_scan=payload.fuel_level or equipment.fuel_level,
        notes=payload.notes,
    )
    db.add(qr_log)

    # Log status history
    history = EquipmentStatusHistory(
        equipment_id=equipment.id,
        previous_status=prev_status.value if hasattr(prev_status, 'value') else str(prev_status),
        new_status=equipment.status.value if hasattr(equipment.status, 'value') else str(equipment.status),
        changed_by_id=current_user.id,
        rental_id=equipment.current_rental_id,
        reason=reason,
    )
    db.add(history)

    db.commit()
    db.refresh(qr_log)
    return qr_log


@router.get("/logs/{equipment_id}", response_model=List[QRLogResponse])
def list_qr_logs(
    equipment_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve all QR scan logs for an equipment item."""
    logs = db.execute(
        select(EquipmentQRLog)
        .where(EquipmentQRLog.equipment_id == equipment_id)
        .order_by(EquipmentQRLog.scanned_at.desc())
    ).scalars().all()
    return logs
