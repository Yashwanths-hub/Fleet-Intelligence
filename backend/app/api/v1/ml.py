"""
ML Pipeline & AI Intelligence Endpoints — CAT SRIP
"""
from typing import List, Dict, Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.auth import get_current_user, require_roles
from app.core.database import get_db
from app.models.user import User, UserRole
from app.models.phase5 import EquipmentAIAnalysis
from app.services.ml_pipeline import run_ml_pipeline_scoring, predict_demand_forecast

router = APIRouter(prefix="/ml", tags=["ML Pipeline & AI Intelligence"])


@router.post("/run-scoring")
def trigger_ml_scoring(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Trigger batch ML pipeline scoring (Isolation Forest, Random Forest, Decision Tree, Groq AI)."""
    run_ml_pipeline_scoring(db)
    return {"status": "success", "message": "ML pipeline scoring completed successfully."}


@router.get("/analysis", response_model=List[Dict[str, Any]])
def list_ai_analysis_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve latest Equipment AI Analysis records from Equipment_AI_Analysis table."""
    records = db.execute(
        select(EquipmentAIAnalysis).order_by(EquipmentAIAnalysis.timestamp.desc()).limit(50)
    ).scalars().all()

    return [
        {
            "id": str(r.id),
            "equipment_id": str(r.equipment_id),
            "health_score": r.health_score,
            "anomaly_score": r.anomaly_score,
            "is_anomaly": r.is_anomaly,
            "anomaly_type": r.anomaly_type,
            "maintenance_risk": r.maintenance_risk,
            "utilization_category": r.utilization_category,
            "confidence": r.confidence,
            "recommendation": r.recommendation,
            "timestamp": r.timestamp.isoformat(),
        }
        for r in records
    ]


@router.get("/demand-forecast")
def get_demand_forecast(
    current_user: User = Depends(get_current_user),
):
    """Retrieve Prophet next-month demand forecast predictions."""
    return predict_demand_forecast()
