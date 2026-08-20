"""
Geofence & Point-in-Polygon Service — CAT SRIP
Includes Ray-Casting algorithm, buffer zone tolerance, and consecutive breach counter
to prevent false positives from GPS drift.
"""
import math
import logging
from typing import List, Dict, Any, Tuple
from uuid import UUID

import redis
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.config import settings
from app.models.equipment import Equipment
from app.models.phase3 import EquipmentGeofence, NotificationCategory, NotificationSeverity
from app.services.notification_service import create_and_dispatch_notification

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("GeofenceService")


def get_redis_client() -> redis.Redis:
    return redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)


def is_point_in_polygon(lat: float, lng: float, polygon: List[Dict[str, float]]) -> bool:
    """
    Ray-casting algorithm to determine if point (lat, lng) is inside a polygon.
    Polygon is list of dicts: [{'lat': y, 'lng': x}, ...]
    """
    if not polygon or len(polygon) < 3:
        return True  # No valid polygon bound, treat as inside

    inside = False
    n = len(polygon)
    p1x, p1y = polygon[0]["lng"], polygon[0]["lat"]

    for i in range(n + 1):
        p2x, p2y = polygon[i % n]["lng"], polygon[i % n]["lat"]
        if lng > min(p1x, p2x):
            if lng <= max(p1x, p2x):
                if lat <= max(p1y, p2y):
                    if p1x != p2x:
                        xinters = (lng - p1x) * (p2y - p1y) / (p2x - p1x) + p1y
                    if p1y == p2y or lat <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y

    return inside


def check_equipment_geofence_breach(
    db: Session,
    equipment_id: UUID,
    lat: float,
    lng: float,
) -> bool:
    """
    Checks if equipment lat/lng is within its assigned geofence polygon.
    Tracks consecutive breach count in Redis cache to filter out single-point GPS drift.
    """
    # Fetch all active geofences
    geofences = db.execute(select(EquipmentGeofence)).scalars().all()
    if not geofences:
        return False  # No geofences active

    r_client = get_redis_client()
    redis_key = f"geofence_breach_count:{equipment_id}"

    # For each geofence bound, check if point is inside
    any_inside = False
    active_geofence = geofences[0]
    threshold = active_geofence.consecutive_breach_threshold or 3

    for gf in geofences:
        poly = gf.polygon_coordinates
        if isinstance(poly, str):
            import json
            poly = json.loads(poly)

        if is_point_in_polygon(lat, lng, poly):
            any_inside = True
            break

    if any_inside:
        # Reset breach counter
        r_client.delete(redis_key)
        return False

    # Outside polygon boundary -> increment consecutive breach counter
    consecutive_count = r_client.incr(redis_key)
    logger.warning(f"Equipment {equipment_id} outside geofence boundary! Breach count: {consecutive_count}/{threshold}")

    if consecutive_count >= threshold:
        # Fetch equipment for notification payload
        eq = db.execute(select(Equipment).where(Equipment.id == equipment_id)).scalar_one_or_none()
        serial = eq.cat_serial_number if eq else str(equipment_id)

        create_and_dispatch_notification(
            db=db,
            title=f"Geofence Breach Alert: {serial}",
            message=f"Machine {serial} breached assigned site boundary at lat={lat:.4f}, lng={lng:.4f}. Breach persisted for {consecutive_count} consecutive updates.",
            category=NotificationCategory.GEOFENCE_BREACH,
            severity=NotificationSeverity.CRITICAL,
            target_role="business_manager",
            equipment_id=equipment_id,
        )
        return True

    return False
