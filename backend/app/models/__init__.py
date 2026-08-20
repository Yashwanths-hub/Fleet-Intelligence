"""CAT SRIP Models package — exports all ORM models."""
from app.models.base import Base
from app.models.user import User, UserRole
from app.models.equipment import Equipment, EquipmentStatus, EquipmentCategory
from app.models.rental import Rental, RentalStatus, EquipmentStatusHistory
from app.models.telemetry import EquipmentQRLog, EquipmentTelemetry, QRScanType
from app.models.phase3 import (
    Site, EquipmentGeofence, Notification, EquipmentDamageReport,
    NotificationCategory, NotificationSeverity, DamageSeverity
)
from app.models.phase4 import (
    EquipmentHealthHistory, WeatherHistory, RentalExtensionRecommendation, HealthBand
)
from app.models.phase5 import (
    EquipmentAIAnalysis, CustomerProfile, CustomerRegistrationStatus
)

__all__ = [
    "Base",
    "User", "UserRole",
    "Equipment", "EquipmentStatus", "EquipmentCategory",
    "Rental", "RentalStatus", "EquipmentStatusHistory",
    "EquipmentQRLog", "EquipmentTelemetry", "QRScanType",
    "Site", "EquipmentGeofence", "Notification", "EquipmentDamageReport",
    "NotificationCategory", "NotificationSeverity", "DamageSeverity",
    "EquipmentHealthHistory", "WeatherHistory", "RentalExtensionRecommendation", "HealthBand",
    "EquipmentAIAnalysis", "CustomerProfile", "CustomerRegistrationStatus",
]
