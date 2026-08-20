"""
Analyst Dashboard & Fleet Metrics Endpoints — CAT SRIP
Provides data for Fleet Health, Utilization, Idle Hours, Weather Recommendations,
Site Performance, and Machine Comparisons.
"""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.core.auth import get_current_user, require_roles
from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.equipment import Equipment, EquipmentStatus
from app.models.rental import Rental, RentalStatus
from app.models.phase4 import (
    EquipmentHealthHistory, WeatherHistory, RentalExtensionRecommendation, HealthBand
)
from app.schemas.phase4 import (
    FleetHealthSummary, FleetUtilizationSummary, MachineComparisonItem,
    WeatherRecommendationResponse, HealthHistoryResponse
)
from app.services.health_service import recompute_all_health_scores
from app.services.weather_service import evaluate_weather_extension_recommendations

router = APIRouter(prefix="/analyst", tags=["Analyst Dashboard"])


@router.get("/fleet-health-summary", response_model=FleetHealthSummary)
def get_fleet_health_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve distribution of equipment health scores and overall average."""
    machines = db.execute(select(Equipment).where(Equipment.is_active == True)).scalars().all()

    excellent = sum(1 for m in machines if (m.health_score or 100) >= 85)
    needs_maint = sum(1 for m in machines if 50 <= (m.health_score or 100) < 85)
    critical = sum(1 for m in machines if (m.health_score or 100) < 50)
    avg_score = (sum((m.health_score or 100) for m in machines) / len(machines)) if machines else 100.0

    return FleetHealthSummary(
        excellent_count=excellent,
        needs_maintenance_count=needs_maint,
        critical_count=critical,
        average_health_score=round(avg_score, 1),
    )


@router.get("/utilization", response_model=FleetUtilizationSummary)
def get_fleet_utilization(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve fleet utilization, idle hours, and active rented metrics."""
    machines = db.execute(select(Equipment).where(Equipment.is_active == True)).scalars().all()
    total = len(machines)
    if total == 0:
        return FleetUtilizationSummary(
            total_equipment=0, active_rented_count=0, idle_count=0,
            maintenance_count=0, utilization_rate_percent=0.0,
            average_idle_hours=0.0, total_working_hours=0.0,
        )

    rented = sum(1 for m in machines if m.status in [EquipmentStatus.RENTED, EquipmentStatus.ACTIVE])
    idle = sum(1 for m in machines if m.status == EquipmentStatus.IDLE)
    maint = sum(1 for m in machines if m.status in [EquipmentStatus.MAINTENANCE, EquipmentStatus.NEEDS_INSPECTION])

    util_rate = (rented / total) * 100.0
    avg_idle = sum((m.idle_hours or 0.0) for m in machines) / total
    total_working = sum(((m.engine_hours or 0.0) - (m.idle_hours or 0.0)) for m in machines)

    return FleetUtilizationSummary(
        total_equipment=total,
        active_rented_count=rented,
        idle_count=idle,
        maintenance_count=maint,
        utilization_rate_percent=round(util_rate, 1),
        average_idle_hours=round(avg_idle, 1),
        total_working_hours=round(total_working, 1),
    )


@router.get("/machine-comparison", response_model=List[MachineComparisonItem])
def get_machine_comparison(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve performance metrics comparison across all active machines."""
    machines = db.execute(select(Equipment).where(Equipment.is_active == True)).scalars().all()
    return [
        MachineComparisonItem(
            equipment_id=m.id,
            cat_serial_number=m.cat_serial_number,
            model=m.model,
            health_score=m.health_score or 100.0,
            fuel_level=m.fuel_level,
            engine_hours=m.engine_hours,
            idle_hours=m.idle_hours,
            status=m.status.value if hasattr(m.status, 'value') else str(m.status),
        )
        for m in machines
    ]


@router.get("/weather-recommendations", response_model=List[WeatherRecommendationResponse])
def get_weather_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve weather-based rental extension recommendations."""
    evaluate_weather_extension_recommendations(db)
    return db.execute(
        select(RentalExtensionRecommendation)
        .where(RentalExtensionRecommendation.is_dismissed == False)
        .order_by(RentalExtensionRecommendation.created_at.desc())
    ).scalars().all()


@router.post("/recompute-health")
def trigger_health_recomputation(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Trigger manual recomputation of all equipment health scores."""
    recompute_all_health_scores(db)
    return {"status": "success", "message": "Equipment health scores recomputed"}
