"""
Mock IoT Telemetry Producer — CAT SRIP
Generates realistic telemetry packets for active Caterpillar equipment
and publishes them to the `equipment.telemetry` Kafka topic.
"""
import json
import logging
import random
import time
from datetime import datetime, timezone
from typing import List, Dict, Any

from kafka import KafkaProducer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.equipment import Equipment, EquipmentStatus

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TelemetryProducer")


def get_kafka_producer() -> KafkaProducer:
    return KafkaProducer(
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
        request_timeout_ms=5000,
    )


def generate_packet(eq: Equipment) -> Dict[str, Any]:
    """Generate plausible telemetry packet based on current state."""
    # Simulate slight GPS drift / movement near Mumbai/Pune coordinates
    base_lat = eq.latitude or 19.0760
    base_lng = eq.longitude or 72.8777
    lat_drift = (random.random() - 0.5) * 0.002
    lng_drift = (random.random() - 0.5) * 0.002

    current_lat = round(base_lat + lat_drift, 6)
    current_lng = round(base_lng + lng_drift, 6)

    # Fuel slowly decreases
    fuel = max(5.0, round((eq.fuel_level or 100.0) - random.uniform(0.01, 0.05), 1))
    
    # Engine hours slowly increase
    engine_hrs = round((eq.engine_hours or 100.0) + 0.01, 2)
    idle_hrs = round((eq.idle_hours or 10.0) + (0.005 if random.random() > 0.7 else 0.0), 2)
    
    speed = round(random.uniform(5.0, 35.0), 1) if eq.status == EquipmentStatus.ACTIVE else 0.0
    rpm = int(random.uniform(1400, 2200)) if eq.status == EquipmentStatus.ACTIVE else 0

    return {
        "equipment_id": str(eq.id),
        "cat_serial_number": eq.cat_serial_number,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "latitude": current_lat,
        "longitude": current_lng,
        "speed_kmh": speed,
        "fuel_level": fuel,
        "rpm": rpm,
        "engine_hours": engine_hrs,
        "idle_hours": idle_hrs,
        "coolant_temp_c": round(random.uniform(85.0, 95.0), 1),
        "battery_volts": round(random.uniform(24.0, 27.5), 1),
        "fault_codes": "NONE" if random.random() > 0.05 else "E-102_HYD_TEMP",
        "status": eq.status.value if hasattr(eq.status, "value") else str(eq.status),
    }


def run_producer_loop(interval_seconds: int = 5, max_ticks: int = None):
    logger.info("Starting Telemetry Producer loop...")
    producer = get_kafka_producer()
    ticks = 0

    while True:
        try:
            db: Session = SessionLocal()
            # Fetch equipment that are ACTIVE, RENTED, or AVAILABLE for telemetry simulation
            equipments = db.execute(
                select(Equipment).where(Equipment.is_active == True)
            ).scalars().all()

            if not equipments:
                logger.info("No active equipment found for telemetry simulation.")
            else:
                for eq in equipments:
                    packet = generate_packet(eq)
                    producer.send(settings.KAFKA_TOPIC_TELEMETRY, value=packet)
                    logger.info(f"Published telemetry for {eq.cat_serial_number}: lat={packet['latitude']}, fuel={packet['fuel_level']}%")

            producer.flush()
            db.close()
        except Exception as e:
            logger.error(f"Error in telemetry producer loop: {e}")

        ticks += 1
        if max_ticks and ticks >= max_ticks:
            break

        time.sleep(interval_seconds)


if __name__ == "__main__":
    run_producer_loop()
