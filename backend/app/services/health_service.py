"""
Equipment Health Score Calculation Engine — CAT SRIP
Computes Health Score (0-100) based on telemetry indicators, maintenance history,
idle ratios, coolant temperature, fault codes, and battery voltage.
Classifies into Health Bands:
- 85-100: EXCELLENT
- 50-84:  NEEDS_MAINTENANCE
- 0-49:   CRITICAL
"""
import logging
from datetime import datetime, timezone
from typing import Dict, Any, Tuple
from uuid import UUID

from sqlalchemy.orm import Session
from sqlalchemy import select

from app.models.equipment import Equipment, EquipmentStatus
from app.models.phase4 import EquipmentHealthHistory, HealthBand
from app.models.phase3 import NotificationCategory, NotificationSeverity
from app.services.notification_service import create_and_dispatch_notification

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("HealthService")


def compute_equipment_health_score(eq: Equipment) -> Tuple[float, HealthBand, str]:
    """
    Computes health score (0-100) for a given machine and returns (score, band, penalty_summary).
    """
    score = 100.0
    penalties = []

    # 1. Coolant Temperature check (Normal: 75-92 C)
    if eq.coolant_temp_c is not None:
        if eq.coolant_temp_c > 105:
            score -= 30.0
            penalties.append(f"Severe overheating ({eq.coolant_temp_c:.1f}°C, -30 pts)")
        elif eq.coolant_temp_c > 95:
            score -= 15.0
            penalties.append(f"High engine temp ({eq.coolant_temp_c:.1f}°C, -15 pts)")

    # 2. Idle time ratio check
    if eq.engine_hours and eq.engine_hours > 0 and eq.idle_hours:
        idle_ratio = eq.idle_hours / eq.engine_hours
        if idle_ratio > 0.50:
            score -= 20.0
            penalties.append(f"Excessive idle time ({idle_ratio*100:.0f}%, -20 pts)")
        elif idle_ratio > 0.35:
            score -= 10.0
            penalties.append(f"Elevated idle time ({idle_ratio*100:.0f}%, -10 pts)")

    # 3. Battery Voltage check (Normal: 24.0V - 28.0V)
    if eq.battery_volts is not None:
        if eq.battery_volts < 23.0:
            score -= 20.0
            penalties.append(f"Low battery voltage ({eq.battery_volts:.1f}V, -20 pts)")
        elif eq.battery_volts < 24.5:
            score -= 10.0
            penalties.append(f"Suboptimal battery voltage ({eq.battery_volts:.1f}V, -10 pts)")

    # 4. Engine hours threshold since last maintenance
    if eq.next_maintenance_due_hours and eq.engine_hours:
        if eq.engine_hours >= eq.next_maintenance_due_hours:
            score -= 25.0
            penalties.append(f"Overdue for scheduled maintenance ({eq.engine_hours:.0f}h >= {eq.next_maintenance_due_hours:.0f}h, -25 pts)")
        elif (eq.next_maintenance_due_hours - eq.engine_hours) <= 50:
            score -= 10.0
            penalties.append(f"Maintenance due soon (within {eq.next_maintenance_due_hours - eq.engine_hours:.0f}h, -10 pts)")

    # 5. Equipment Status penalties
    if eq.status == EquipmentStatus.NEEDS_INSPECTION:
        score -= 25.0
        penalties.append("Pending damage inspection (-25 pts)")
    elif eq.status == EquipmentStatus.MAINTENANCE:
        score -= 40.0
        penalties.append("Currently undergoing maintenance (-40 pts)")

    # Clamp score to [0.0, 100.0]
    final_score = max(0.0, min(100.0, score))

    # Classify band
    if final_score >= 85.0:
        band = HealthBand.EXCELLENT
    elif final_score >= 50.0:
        band = HealthBand.NEEDS_MAINTENANCE
    else:
        band = HealthBand.CRITICAL

    penalty_str = " | ".join(penalties) if penalties else "All parameters nominal"
    return final_score, band, penalty_str


def recompute_all_health_scores(db: Session):
    """
    Recomputes health scores for all active equipment in the database,
    updates Equipment master, and appends a point-in-time record to EquipmentHealthHistory.
    """
    equipment_list = db.execute(select(Equipment).where(Equipment.is_active == True)).scalars().all()
    logger.info(f"Recomputing health scores for {len(equipment_list)} machines...")

    for eq in equipment_list:
        score, band, penalty_str = compute_equipment_health_score(eq)
        eq.health_score = final_score = score

        # Record history point
        idle_ratio = (eq.idle_hours / eq.engine_hours) if (eq.engine_hours and eq.idle_hours) else 0.0
        history = EquipmentHealthHistory(
            equipment_id=eq.id,
            health_score=score,
            health_band=band,
            coolant_temp_c=eq.coolant_temp_c,
            idle_ratio=idle_ratio,
            penalty_breakdown=penalty_str,
        )
        db.add(history)

        # Dispatch alert if score dropped into CRITICAL
        if band == HealthBand.CRITICAL:
            create_and_dispatch_notification(
                db=db,
                title=f"Critical Health Alert: {eq.cat_serial_number}",
                message=f"Machine {eq.cat_serial_number} health score dropped to {score:.0f}/100. Penalties: {penalty_str}",
                category=NotificationCategory.MAINTENANCE_DUE,
                severity=NotificationSeverity.CRITICAL,
                target_role="business_manager",
                equipment_id=eq.id,
            )

    db.commit()
    logger.info("Health score recomputation cycle complete.")
