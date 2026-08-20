"""
CAT SRIP — API v1 Router
Aggregates all v1 endpoint routers into a single APIRouter.
"""
from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.health import router as health_router
from app.api.v1.equipment import router as equipment_router
from app.api.v1.rentals import router as rentals_router
from app.api.v1.qr import router as qr_router
from app.api.v1.notifications import router as notifications_router
from app.api.v1.damage import router as damage_router
from app.api.v1.geofence import router as geofence_router
from app.api.v1.analyst import router as analyst_router
from app.api.v1.ml import router as ml_router
from app.api.v1.reports import router as reports_router
from app.api.v1.customer import router as customer_router

api_router = APIRouter()

# ── Registered route groups ────────────────────────────────
api_router.include_router(health_router, tags=["Health"])
api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(equipment_router)
api_router.include_router(rentals_router)
api_router.include_router(qr_router)
api_router.include_router(notifications_router)
api_router.include_router(damage_router)
api_router.include_router(geofence_router)
api_router.include_router(analyst_router)
api_router.include_router(ml_router)
api_router.include_router(reports_router)
api_router.include_router(customer_router)
