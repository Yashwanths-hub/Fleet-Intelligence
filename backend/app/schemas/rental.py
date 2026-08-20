"""
Pydantic Schemas for Rentals — CAT SRIP
"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field

from app.models.rental import RentalStatus
from app.schemas.equipment import EquipmentResponse


class RentalCreate(BaseModel):
    equipment_id: UUID
    dealer_id: Optional[UUID] = None
    customer_name: str = Field(..., example="L&T Construction")
    site_location: str = Field(..., example="Mumbai Port Extension Site #4")
    start_date: datetime
    end_date: datetime
    notes: Optional[str] = None


class RentalUpdate(BaseModel):
    end_date: Optional[datetime] = None
    notes: Optional[str] = None
    status: Optional[RentalStatus] = None


class RentalResponse(BaseModel):
    id: UUID
    rental_code: str
    equipment_id: UUID
    dealer_id: Optional[UUID] = None
    created_by_id: Optional[UUID] = None
    customer_name: str
    site_location: str
    start_date: datetime
    end_date: datetime
    status: RentalStatus
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    equipment: Optional[EquipmentResponse] = None

    class Config:
        from_attributes = True
