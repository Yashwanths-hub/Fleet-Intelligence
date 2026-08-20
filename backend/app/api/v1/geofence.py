"""
Geofence Management Endpoints — CAT SRIP
"""
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.auth import get_current_user, require_roles
from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.phase3 import EquipmentGeofence
from app.schemas.phase3 import GeofenceCreate, GeofenceResponse

router = APIRouter(prefix="/geofences", tags=["Geofencing"])


@router.get("", response_model=List[GeofenceResponse])
def list_geofences(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve all site geofences."""
    return db.execute(select(EquipmentGeofence)).scalars().all()


@router.post(
    "",
    response_model=GeofenceResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.BUSINESS_MANAGER, UserRole.DEALER))],
)
def create_geofence(
    data: GeofenceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create site geofence polygon (business_manager only)."""
    gf = EquipmentGeofence(
        site_id=data.site_id,
        name=data.name,
        polygon_coordinates=data.polygon_coordinates,
        buffer_meters=data.buffer_meters or 15.0,
        consecutive_breach_threshold=data.consecutive_breach_threshold or 3,
    )
    db.add(gf)
    db.commit()
    db.refresh(gf)
    return gf
