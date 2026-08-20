"""
Centralized Notification Center Service — CAT SRIP
Handles creating notifications in DB, pushing to Redis Pub/Sub WebSocket gateway,
and updating unread state.
"""
import json
import logging
from datetime import datetime, timezone
from typing import Optional, List
from uuid import UUID

import redis
from sqlalchemy.orm import Session
from sqlalchemy import select, update

from app.core.config import settings
from app.models.phase3 import (
    Notification, NotificationCategory, NotificationSeverity
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("NotificationService")


def get_redis_client() -> redis.Redis:
    return redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)


def create_and_dispatch_notification(
    db: Session,
    title: str,
    message: str,
    category: NotificationCategory,
    severity: NotificationSeverity = NotificationSeverity.INFO,
    user_id: Optional[UUID] = None,
    target_role: Optional[str] = None,
    equipment_id: Optional[UUID] = None,
    rental_id: Optional[UUID] = None,
) -> Notification:
    """
    Creates a notification entry in PostgreSQL and publishes it live to Redis/WebSocket.
    """
    notification = Notification(
        title=title,
        message=message,
        category=category,
        severity=severity,
        user_id=user_id,
        target_role=target_role,
        equipment_id=equipment_id,
        rental_id=rental_id,
        is_read=False,
    )
    db.add(notification)
    db.commit()
    db.refresh(notification)

    # Broadcast via Redis
    try:
        r_client = get_redis_client()
        event_payload = {
            "event_type": "NOTIFICATION",
            "id": str(notification.id),
            "title": title,
            "message": message,
            "category": category.value if hasattr(category, "value") else str(category),
            "severity": severity.value if hasattr(severity, "value") else str(severity),
            "user_id": str(user_id) if user_id else None,
            "target_role": target_role,
            "equipment_id": str(equipment_id) if equipment_id else None,
            "timestamp": notification.created_at.isoformat(),
        }
        r_client.publish("srip_events", json.dumps(event_payload))
        logger.info(f"Dispatched notification: {title} ({category})")
    except Exception as e:
        logger.error(f"Failed to publish notification to Redis: {e}")

    return notification
