"""
Notification Center Endpoints — CAT SRIP
"""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import select, update, or_

from app.core.auth import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.models.phase3 import Notification
from app.schemas.phase3 import NotificationResponse

router = APIRouter(prefix="/notifications", tags=["Notification Center"])


@router.get("", response_model=List[NotificationResponse])
def list_user_notifications(
    unread_only: bool = Query(False),
    limit: int = Query(50, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve notifications targeted for the logged-in user or their role."""
    user_role_str = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)

    query = select(Notification).where(
        or_(
            Notification.user_id == current_user.id,
            Notification.target_role == user_role_str,
            Notification.user_id == None
        )
    )

    if unread_only:
        query = query.where(Notification.is_read == False)

    query = query.order_by(Notification.created_at.desc()).limit(limit)
    notifications = db.execute(query).scalars().all()
    return notifications


@router.patch("/{notification_id}/read", response_model=NotificationResponse)
def mark_notification_read(
    notification_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mark notification as read."""
    n = db.execute(select(Notification).where(Notification.id == notification_id)).scalar_one_or_none()
    if not n:
        raise HTTPException(status_code=404, detail="Notification not found")

    n.is_read = True
    db.commit()
    db.refresh(n)
    return n
