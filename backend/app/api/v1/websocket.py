"""
WebSocket Gateway — CAT SRIP
Streams real-time events (Status Change, Telemetry, Location, QR Scans)
to connected frontend clients using Redis Pub/Sub backend.
"""
import asyncio
import json
import logging
from typing import List

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import redis.asyncio as aioredis

from app.core.config import settings

logger = logging.getLogger("WebSocketGateway")
router = APIRouter(prefix="/ws", tags=["WebSocket Gateway"])


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket client connected. Total clients: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket client disconnected. Remaining clients: {len(self.active_connections)}")

    async def broadcast(self, message: str):
        for connection in list(self.active_connections):
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting to WebSocket client: {e}")
                self.disconnect(connection)


manager = ConnectionManager()


@router.websocket("/fleet")
async def websocket_fleet_endpoint(websocket: WebSocket):
    """
    Real-time WebSocket endpoint for fleet metrics, status updates, and map coordinates.
    Clients receive real-time JSON event packets.
    """
    await manager.connect(websocket)
    redis_conn = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    pubsub = redis_conn.pubsub()
    await pubsub.subscribe("srip_events")

    async def redis_listener():
        try:
            async for message in pubsub.listen():
                if message["type"] == "message":
                    data = message["data"]
                    await manager.broadcast(data)
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error in Redis listener task: {e}")

    listener_task = asyncio.create_task(redis_listener())

    try:
        while True:
            # Keep-alive receive loop
            data = await websocket.receive_text()
            # Optional ping response
            if data == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        listener_task.cancel()
        await pubsub.unsubscribe("srip_events")
        await redis_conn.close()
