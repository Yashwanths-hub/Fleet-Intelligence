"""
CAT SRIP — FastAPI Application Factory
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup / shutdown lifecycle."""
    print(f"CAT SRIP Backend starting - env={settings.APP_ENV}")
    try:
        from app.models import Base
        from app.core.database import engine, SessionLocal
        from app.api.v1.auth import seed_demo
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        try:
            seed_demo(db)
            print("CAT SRIP Backend: Seeded demo users & initial equipment.")
        finally:
            db.close()
    except Exception as e:
        print(f"CAT SRIP Backend DB initialization notice: {e}")
    yield
    print("CAT SRIP Backend shutting down")


def create_application() -> FastAPI:
    application = FastAPI(
        title="CAT SRIP — Smart Rental Intelligence Platform",
        description=(
            "Real-time fleet tracking, utilization analytics, "
            "predictive maintenance, and demand forecasting for "
            "Caterpillar equipment rentals."
        ),
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # ── CORS ───────────────────────────────────────────────────
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    from app.api.v1.websocket import router as ws_router
    application.include_router(api_router, prefix="/api/v1")
    application.include_router(ws_router)

    return application


app = create_application()
