"""
Damage Reporting Endpoints — CAT SRIP
Field operators scan machine / select machine -> report damage with photo upload.
Sets Equipment status -> NEEDS_INSPECTION.
Sends notification to Dealer and Business Manager.
"""
import os
import uuid
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, Form, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.auth import get_current_user, require_roles
from app.core.config import settings
from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.equipment import Equipment, EquipmentStatus
from app.models.rental import EquipmentStatusHistory
from app.models.phase3 import (
    EquipmentDamageReport, DamageSeverity, NotificationCategory, NotificationSeverity
)
from app.schemas.phase3 import DamageReportResponse
from app.services.notification_service import create_and_dispatch_notification

router = APIRouter(prefix="/damage-reports", tags=["Damage Reporting"])


@router.post(
    "",
    response_model=DamageReportResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.FIELD_OPERATOR, UserRole.DEALER, UserRole.BUSINESS_MANAGER))],
)
async def create_damage_report(
    equipment_id: UUID = Form(...),
    severity: DamageSeverity = Form(DamageSeverity.MEDIUM),
    description: str = Form(...),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Submit a damage report with optional photo upload.
    - Saves photo to upload directory.
    - Transitions Equipment status: -> NEEDS_INSPECTION.
    - Dispatches notification to Business Manager and Dealer.
    """
    equipment = db.execute(select(Equipment).where(Equipment.id == equipment_id)).scalar_one_or_none()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")

    photo_url = None
    if file:
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        ext = os.path.splitext(file.filename)[1] or ".jpg"
        filename = f"damage_{uuid.uuid4()}{ext}"
        filepath = os.path.join(settings.UPLOAD_DIR, filename)
        
        contents = await file.read()
        with open(filepath, "wb") as f:
            f.write(contents)
        photo_url = f"/uploads/{filename}"

    report = EquipmentDamageReport(
        equipment_id=equipment.id,
        operator_id=current_user.id,
        rental_id=equipment.current_rental_id,
        severity=severity,
        description=description,
        photo_url=photo_url,
    )
    db.add(report)

    # Transition machine status -> NEEDS_INSPECTION
    prev_status = equipment.status
    equipment.status = EquipmentStatus.NEEDS_INSPECTION

    # Record audit trail
    history = EquipmentStatusHistory(
        equipment_id=equipment.id,
        previous_status=prev_status.value if hasattr(prev_status, 'value') else str(prev_status),
        new_status=EquipmentStatus.NEEDS_INSPECTION.value,
        changed_by_id=current_user.id,
        rental_id=equipment.current_rental_id,
        reason=f"Damage reported ({severity.value}): {description[:50]}",
    )
    db.add(history)
    db.commit()
    db.refresh(report)

    # Dispatch alerts to business manager and dealer
    create_and_dispatch_notification(
        db=db,
        title=f"Damage Reported: {equipment.cat_serial_number}",
        message=f"Severity {severity.value}: {description}. Reported by {current_user.email}.",
        category=NotificationCategory.DAMAGE_REPORTED,
        severity=NotificationSeverity.CRITICAL if severity == DamageSeverity.CRITICAL else NotificationSeverity.WARNING,
        target_role="business_manager",
        equipment_id=equipment.id,
    )

    return report


@router.get("", response_model=List[DamageReportResponse])
def list_damage_reports(
    equipment_id: Optional[UUID] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all damage reports."""
    query = select(EquipmentDamageReport).order_by(EquipmentDamageReport.created_at.desc())
    if equipment_id:
        query = query.where(EquipmentDamageReport.equipment_id == equipment_id)
    return db.execute(query).scalars().all()
