"""
CAT SRIP — Authentication Endpoints
POST /api/v1/auth/login    — exchange credentials for tokens
POST /api/v1/auth/refresh  — exchange refresh token for new access token
POST /api/v1/auth/logout   — invalidate tokens (blocklist in Redis)
GET  /api/v1/auth/me       — return current user profile
"""
from datetime import datetime, timezone
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
import bcrypt
from sqlalchemy.orm import Session

from app.core.auth import (
    create_access_token,
    create_refresh_token,
    get_current_user,
    verify_token,
)
from app.core.database import get_db
from app.models.user import User

router = APIRouter()

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))


# ── Pydantic Schemas ────────────────────────────────────────

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str


class RefreshRequest(BaseModel):
    refresh_token: str


class UserProfile(BaseModel):
    id: str
    email: str
    first_name: str
    last_name: str
    role: str
    is_active: bool

    class Config:
        from_attributes = True


# ── Endpoints ───────────────────────────────────────────────

@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate and receive JWT tokens",
)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """
    Validate credentials and return access + refresh tokens.
    The access token carries the user's role in its payload.
    """
    user = db.query(User).filter(
        User.email == payload.email.lower().strip(),
        User.is_active == True,
    ).first()

    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Update last_login
    user.last_login = datetime.now(timezone.utc)
    db.commit()

    user_id = str(user.id)
    role = user.role.value

    return TokenResponse(
        access_token=create_access_token(subject=user_id, role=role),
        refresh_token=create_refresh_token(subject=user_id, role=role),
        role=role,
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token using a valid refresh token",
)
def refresh_token(payload: RefreshRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Exchange a valid refresh token for a new access + refresh token pair."""
    token_payload = verify_token(payload.refresh_token, expected_type="refresh")
    user_id_str = token_payload["sub"]
    role = token_payload["role"]

    # Convert string UUID → uuid.UUID so SQLAlchemy's UUID column can process it
    # (SQLite's UUID type calls .hex on the value; a plain string doesn't have that)
    try:
        user_id = uuid.UUID(user_id_str)
    except (ValueError, AttributeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token subject",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )

    return TokenResponse(
        access_token=create_access_token(subject=user_id_str, role=role),
        refresh_token=create_refresh_token(subject=user_id_str, role=role),
        role=role,
    )


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Logout (client should discard tokens)",
)
def logout(current_user: User = Depends(get_current_user)):
    """
    Stateless logout — instructs client to discard tokens.
    Phase 2: add Redis token blocklist for server-side invalidation.
    """
    # TODO Phase 2: add token JTI to Redis blocklist with TTL = access token expiry
    return None


@router.get(
    "/me",
    response_model=UserProfile,
    summary="Get current user profile",
)
def get_me(current_user: User = Depends(get_current_user)) -> UserProfile:
    """Return the profile of the authenticated user."""
    return UserProfile(
        id=str(current_user.id),
        email=current_user.email,
        first_name=current_user.first_name,
        last_name=current_user.last_name,
        role=current_user.role.value,
        is_active=current_user.is_active,
    )


@router.post("/seed-demo", summary="Seed demo users & initial equipment")
def seed_demo(db: Session = Depends(get_db)):
    """Seed standard demo accounts and equipment if missing."""
    from app.models.user import UserRole
    from app.models.equipment import Equipment, EquipmentStatus, EquipmentCategory

    demo_users = [
        ("manager@cat.com", "Business", "Manager", UserRole.BUSINESS_MANAGER),
        ("dealer@cat.com", "Mumbai", "Dealer", UserRole.DEALER),
        ("operator@cat.com", "John", "Operator", UserRole.FIELD_OPERATOR),
        ("analyst@cat.com", "Sara", "Analyst", UserRole.ANALYST),
        ("customer@cat.com", "Apex", "Infra", UserRole.CUSTOMER),
    ]

    created_users = []
    for email, first, last, role in demo_users:
        user = db.query(User).filter(User.email == email).first()
        if not user:
            user = User(
                email=email,
                hashed_password=hash_password("CatPass123!"),
                first_name=first,
                last_name=last,
                role=role,
                is_active=True,
            )
            db.add(user)
            created_users.append(email)

    db.flush()

    # Seed 3 initial equipment items if database equipment table is empty
    eq_count = db.query(Equipment).count()
    if eq_count == 0:
        demo_eq = [
            Equipment(
                cat_serial_number="CAT-320-EX-00101",
                model="CAT 320 Hydraulic Excavator",
                category=EquipmentCategory.EXCAVATOR,
                year_manufactured=2024,
                status=EquipmentStatus.AVAILABLE,
                fuel_level=85.0,
                engine_hours=1240.5,
                idle_hours=320.0,
                health_score=94.0,
                latitude=19.0760,
                longitude=72.8777,
                current_site_location="Mumbai Central Yard",
            ),
            Equipment(
                cat_serial_number="CAT-D6-BD-00204",
                model="CAT D6 Dozer",
                category=EquipmentCategory.BULLDOZER,
                year_manufactured=2023,
                status=EquipmentStatus.AVAILABLE,
                fuel_level=62.0,
                engine_hours=2150.0,
                idle_hours=510.0,
                health_score=88.0,
                latitude=18.5204,
                longitude=73.8567,
                current_site_location="Pune Equipment Depot",
            ),
            Equipment(
                cat_serial_number="CAT-950-WL-00308",
                model="CAT 950 Wheel Loader",
                category=EquipmentCategory.WHEEL_LOADER,
                year_manufactured=2024,
                status=EquipmentStatus.MAINTENANCE,
                fuel_level=40.0,
                engine_hours=890.2,
                idle_hours=140.0,
                health_score=45.0,
                latitude=19.2183,
                longitude=72.9781,
                current_site_location="Thane Repair Workshop",
                notes="Hydraulic pressure warning flag — scheduled maintenance in progress.",
            ),
        ]
        for eq in demo_eq:
            db.add(eq)

    db.commit()
    return {"message": "Demo data successfully seeded", "users_created": created_users}

