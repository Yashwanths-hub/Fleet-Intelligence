"""
Pydantic Schemas for Phase 3: Notifications, Geofences, Damage Reports — CAT SRIP
"""
from datetime import datetime
from typing import Optional, List, Dict
from uuid import UUID
from pydantic import BaseModel, Field

from app.models.phase3 import (
    NotificationCategory, NotificationSeverity, DamageSeverity
)


class NotificationResponse(BaseModel):
    id: UUID
    user_id: Optional[UUID] = None
    target_role: Optional[str] = None
    title: str
    message: str
    category: NotificationCategory
    severity: NotificationSeverity
    equipment_id: Optional[UUID] = None
    rental_id: Optional[UUID] = None
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class GeofenceCreate(BaseModel):
    site_id: Optional[UUID] = None
    name: str = Field(..., example="Mumbai Central Site Geofence")
    polygon_coordinates: List[Dict[str, float]] = Field(
        ...,
        example=[
            {"lat": 19.0700, "lng": 72.8700},
            {"lat": 19.0800, "lng": 72.8700},
            {"lat": 19.0800, "lng": 72.8800},
            {"lat": 19.0700, "lng": 72.8800},
        ]
    )
    buffer_meters: Optional[float] = 15.0
    consecutive_breach_threshold: Optional[int] = 3


class GeofenceResponse(GeofenceCreate):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


class DamageReportCreate(BaseModel):
    equipment_id: UUID
    severity: DamageSeverity = Field(default=DamageSeverity.MEDIUM)
    description: str = Field(..., example="Hydraulic hose leak detected on boom arm.")


class DamageReportResponse(BaseModel):
    id: UUID
    equipment_id: UUID
    operator_id: UUID
    rental_id: Optional[UUID] = None
    severity: DamageSeverity
    description: str
    photo_url: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
