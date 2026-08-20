"""
CAT SRIP — Health Check Endpoints
GET /api/v1/health — public, checks all infra dependencies
"""
import redis as redis_lib
from fastapi import APIRouter
from pydantic import BaseModel

from app.core.config import settings
from app.core.database import check_db_connection

router = APIRouter()


class ServiceStatus(BaseModel):
    status: str          # "ok" | "degraded" | "down"
    detail: str | None = None


class HealthResponse(BaseModel):
    status: str
    version: str
    environment: str
    services: dict[str, ServiceStatus]


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Infrastructure health check",
    description="Returns the health status of all backing services. "
                "Returns 200 even if a dependency is degraded — "
                "check `status` field in the response body.",
)
def health_check() -> HealthResponse:
    """
    Public health endpoint — no auth required.
    Used by docker-compose healthcheck and monitoring.
    """
    services: dict[str, ServiceStatus] = {}

    # ── PostgreSQL ──────────────────────────────────────────
    try:
        db_ok = check_db_connection()
        services["postgres"] = ServiceStatus(
            status="ok" if db_ok else "down",
            detail=None if db_ok else "Connection failed",
        )
    except Exception as e:
        services["postgres"] = ServiceStatus(status="down", detail=str(e))

    # ── Redis ───────────────────────────────────────────────
    try:
        r = redis_lib.from_url(settings.REDIS_URL, socket_connect_timeout=2)
        r.ping()
        services["redis"] = ServiceStatus(status="ok")
    except Exception as e:
        services["redis"] = ServiceStatus(status="down", detail=str(e))

    # ── Kafka ───────────────────────────────────────────────
    try:
        from kafka import KafkaProducer
        producer = KafkaProducer(
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
            request_timeout_ms=3000,
            api_version_auto_timeout_ms=3000,
        )
        producer.close()
        services["kafka"] = ServiceStatus(status="ok")
    except Exception as e:
        services["kafka"] = ServiceStatus(status="degraded", detail=str(e))

    # ── Overall status ──────────────────────────────────────
    all_statuses = [s.status for s in services.values()]
    if all(s == "ok" for s in all_statuses):
        overall = "ok"
    elif any(s == "down" for s in all_statuses):
        overall = "degraded"
    else:
        overall = "degraded"

    return HealthResponse(
        status=overall,
        version="0.1.0",
        environment=settings.APP_ENV,
        services=services,
    )
