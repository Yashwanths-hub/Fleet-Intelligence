"""
Pydantic Schemas for Equipment Master — CAT SRIP
"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field

from app.models.equipment import EquipmentStatus, EquipmentCategory


class EquipmentBase(BaseModel):
    cat_serial_number: str = Field(..., example="CAT-320-EX-00101")
    model: str = Field(..., example="CAT 320 Excavator")
    category: EquipmentCategory = Field(default=EquipmentCategory.EXCAVATOR)
    year_manufactured: Optional[int] = Field(default=2024)
    notes: Optional[str] = None


class EquipmentCreate(EquipmentBase):
    fuel_level: Optional[float] = Field(default=100.0, ge=0.0, le=100.0)
    engine_hours: Optional[float] = Field(default=0.0, ge=0.0)
    idle_hours: Optional[float] = Field(default=0.0, ge=0.0)
    health_score: Optional[float] = Field(default=100.0, ge=0.0, le=100.0)
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class EquipmentUpdate(BaseModel):
    model: Optional[str] = None
    category: Optional[EquipmentCategory] = None
    status: Optional[EquipmentStatus] = None
    current_site_location: Optional[str] = None
    current_customer_name: Optional[str] = None
    current_dealer_id: Optional[UUID] = None
    fuel_level: Optional[float] = None
    engine_hours: Optional[float] = None
    idle_hours: Optional[float] = None
    health_score: Optional[float] = None
    coolant_temp_c: Optional[float] = None
    battery_volts: Optional[float] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None


class EquipmentStatusHistoryResponse(BaseModel):
    id: UUID
    equipment_id: UUID
    previous_status: str
    new_status: str
    changed_by_id: Optional[UUID] = None
    rental_id: Optional[UUID] = None
    reason: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class EquipmentResponse(EquipmentBase):
    id: UUID
    status: EquipmentStatus
    current_site_location: Optional[str] = None
    current_customer_name: Optional[str] = None
    current_dealer_id: Optional[UUID] = None
    current_operator_id: Optional[UUID] = None
    current_rental_id: Optional[UUID] = None
    
    fuel_level: Optional[float] = None
    engine_hours: Optional[float] = None
    idle_hours: Optional[float] = None
    coolant_temp_c: Optional[float] = None
    battery_volts: Optional[float] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    last_telemetry_at: Optional[datetime] = None
    
    health_score: Optional[float] = None
    next_maintenance_due_hours: Optional[float] = None
    last_maintenance_at: Optional[datetime] = None
    qr_code_url: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
