"""
Pydantic Schemas for Phase 4: Health History, Weather Recommendations, Analyst Dashboard
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from pydantic import BaseModel

from app.models.phase4 import HealthBand


class HealthHistoryResponse(BaseModel):
    id: UUID
    equipment_id: UUID
    health_score: float
    health_band: HealthBand
    coolant_temp_c: Optional[float] = None
    idle_ratio: Optional[float] = None
    penalty_breakdown: Optional[str] = None
    computed_at: datetime

    class Config:
        from_attributes = True


class WeatherRecommendationResponse(BaseModel):
    id: UUID
    rental_id: UUID
    recommended_extension_days: int
    reason: str
    rain_days_predicted: int
    estimated_productivity_loss_percent: float
    is_dismissed: bool
    created_at: datetime

    class Config:
        from_attributes = True


class FleetHealthSummary(BaseModel):
    excellent_count: int
    needs_maintenance_count: int
    critical_count: int
    average_health_score: float


class FleetUtilizationSummary(BaseModel):
    total_equipment: int
    active_rented_count: int
    idle_count: int
    maintenance_count: int
    utilization_rate_percent: float
    average_idle_hours: float
    total_working_hours: float


class MachineComparisonItem(BaseModel):
    equipment_id: UUID
    cat_serial_number: str
    model: str
    health_score: float
    fuel_level: Optional[float] = None
    engine_hours: Optional[float] = None
    idle_hours: Optional[float] = None
    status: str
