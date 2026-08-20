"""
Pydantic Schemas for QR Scan Operations — CAT SRIP
"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field

from app.models.telemetry import QRScanType


class QRScanRequest(BaseModel):
    equipment_serial: str = Field(..., example="CAT-320-EX-00101")
    scan_type: QRScanType = Field(..., example=QRScanType.CHECK_IN)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    engine_hours: Optional[float] = None
    fuel_level: Optional[float] = None
    notes: Optional[str] = None


class QRLogResponse(BaseModel):
    id: UUID
    equipment_id: UUID
    operator_id: UUID
    rental_id: Optional[UUID] = None
    scan_type: QRScanType
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    engine_hours_at_scan: Optional[float] = None
    fuel_level_at_scan: Optional[float] = None
    notes: Optional[str] = None
    scanned_at: datetime

    class Config:
        from_attributes = True
