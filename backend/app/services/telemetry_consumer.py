"""
Telemetry Consumer Service — CAT SRIP
Consumes packets from Kafka `equipment.telemetry`, appends to TimescaleDB
`equipment_telemetry` hypertable, updates `Equipment` master live fields,
and publishes real-time WebSocket events to Redis channel `srip_events`.
"""
import json
import logging
from datetime import datetime, timezone
from uuid import UUID

import redis
from kafka import KafkaConsumer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.models.equipment import Equipment
from app.models.telemetry import EquipmentTelemetry

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("TelemetryConsumer")


def get_redis_client() -> redis.Redis:
    return redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)


def get_kafka_consumer() -> KafkaConsumer:
    return KafkaConsumer(
        settings.KAFKA_TOPIC_TELEMETRY,
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id="srip-telemetry-consumer-group",
        auto_offset_reset="latest",
        value_deserializer=lambda m: json.loads(m.decode("utf-8")),
        request_timeout_ms=10000,
    )


def process_telemetry_packet(db: Session, r_client: redis.Redis, packet: dict):
    try:
        equipment_id = UUID(packet["equipment_id"])
        ts_str = packet.get("timestamp")
        ts = datetime.fromisoformat(ts_str) if ts_str else datetime.now(timezone.utc)

        # 1. Append to TimescaleDB hypertable
        telemetry_record = EquipmentTelemetry(
            timestamp=ts,
            equipment_id=equipment_id,
            latitude=packet.get("latitude"),
            longitude=packet.get("longitude"),
            speed_kmh=packet.get("speed_kmh"),
            fuel_level=packet.get("fuel_level"),
            rpm=packet.get("rpm"),
            engine_hours=packet.get("engine_hours"),
            idle_hours=packet.get("idle_hours"),
            coolant_temp_c=packet.get("coolant_temp_c"),
            battery_volts=packet.get("battery_volts"),
            fault_codes=packet.get("fault_codes"),
        )
        db.add(telemetry_record)

        # 2. Update live fields on Equipment Master
        eq = db.execute(select(Equipment).where(Equipment.id == equipment_id)).scalar_one_or_none()
        if eq:
            if packet.get("latitude") is not None:
                eq.latitude = packet.get("latitude")
            if packet.get("longitude") is not None:
                eq.longitude = packet.get("longitude")
            if packet.get("fuel_level") is not None:
                eq.fuel_level = packet.get("fuel_level")
            if packet.get("engine_hours") is not None:
                eq.engine_hours = packet.get("engine_hours")
            if packet.get("idle_hours") is not None:
                eq.idle_hours = packet.get("idle_hours")
            if packet.get("coolant_temp_c") is not None:
                eq.coolant_temp_c = packet.get("coolant_temp_c")
            if packet.get("battery_volts") is not None:
                eq.battery_volts = packet.get("battery_volts")
            eq.last_telemetry_at = ts

        db.commit()

        # 3. Check Geofence breach threshold
        if packet.get("latitude") and packet.get("longitude"):
            from app.services.geofence_service import check_equipment_geofence_breach
            check_equipment_geofence_breach(db, equipment_id, packet["latitude"], packet["longitude"])

        # 4. Publish to Redis for WebSocket Broadcast
        event_payload = {
            "event_type": "TELEMETRY_UPDATED",
            "equipment_id": str(equipment_id),
            "cat_serial_number": packet.get("cat_serial_number"),
            "latitude": packet.get("latitude"),
            "longitude": packet.get("longitude"),
            "fuel_level": packet.get("fuel_level"),
            "speed_kmh": packet.get("speed_kmh"),
            "engine_hours": packet.get("engine_hours"),
            "status": packet.get("status"),
            "timestamp": ts.isoformat(),
        }
        r_client.publish("srip_events", json.dumps(event_payload))
        logger.info(f"Processed telemetry packet for {equipment_id} -> Redis broadcast sent.")

    except Exception as e:
        db.rollback()
        logger.error(f"Error processing telemetry packet: {e}")


def run_consumer_loop():
    logger.info("Starting Telemetry Consumer loop...")
    consumer = get_kafka_consumer()
    r_client = get_redis_client()

    for message in consumer:
        db: Session = SessionLocal()
        try:
            packet = message.value
            process_telemetry_packet(db, r_client, packet)
        finally:
            db.close()


if __name__ == "__main__":
    run_consumer_loop()
