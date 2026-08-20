"""
CAT SRIP — JWT Authentication & RBAC Middleware
Provides:
  - create_access_token / create_refresh_token
  - verify_token
  - get_current_user  (FastAPI dependency)
  - require_roles(*roles)  (dependency factory for RBAC)
"""
from datetime import datetime, timedelta, timezone
from typing import Optional, List, Callable
import uuid

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db

# Import lazily to avoid circular imports with models
# (models.user imports Base which is defined elsewhere)

security = HTTPBearer()


# ── Token creation ─────────────────────────────────────────

def create_access_token(
    subject: str,
    role: str,
    extra_claims: Optional[dict] = None,
) -> str:
    """
    Create a short-lived JWT access token.
    subject: user UUID as string
    role: one of the UserRole enum values
    """
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub": subject,
        "role": role,
        "type": "access",
        "iat": now,
        "exp": expire,
    }
    if extra_claims:
        payload.update(extra_claims)
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(subject: str, role: str) -> str:
    """Create a long-lived JWT refresh token."""
    now = datetime.now(timezone.utc)
    expire = now + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {
        "sub": subject,
        "role": role,
        "type": "refresh",
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def verify_token(token: str, expected_type: str = "access") -> dict:
    """
    Decode and validate a JWT token.
    Returns the payload dict on success.
    Raises HTTPException(401) on any failure.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
    except JWTError:
        raise credentials_exception

    if payload.get("type") != expected_type:
        raise credentials_exception

    if payload.get("sub") is None:
        raise credentials_exception

    return payload


# ── FastAPI dependencies ───────────────────────────────────

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    """
    FastAPI dependency: validates Bearer token, returns the User ORM object.
    Import User model inside to avoid circular imports at module level.
    """
    from app.models.user import User

    payload = verify_token(credentials.credentials, expected_type="access")
    user_id_str: str = payload.get("sub")

    # Convert the string UUID from the JWT back to a UUID object so
    # SQLAlchemy's UUID column type can process it correctly (required for SQLite).
    try:
        user_id = uuid.UUID(user_id_str)
    except (ValueError, AttributeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token subject",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_roles(*allowed_roles: str) -> Callable:
    """
    RBAC dependency factory.
    Usage:
        @router.get("/admin-only")
        def admin_only(user = Depends(require_roles("business_manager"))):
            ...

    Accepts multiple roles:
        Depends(require_roles("business_manager", "dealer"))
    """
    async def role_checker(current_user=Depends(get_current_user)):
        from app.models.user import UserRole

        user_role = current_user.role.value if hasattr(current_user.role, "value") else current_user.role
        if user_role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    f"Access denied. Required roles: {list(allowed_roles)}. "
                    f"Your role: {user_role}"
                ),
            )
        return current_user

    return role_checker
