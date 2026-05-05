"""
WebSocket router for real-time AI operation progress updates.
"""
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from jose import jwt, JWTError

from config import settings
from services.progress_manager import progress_manager

logger = logging.getLogger(__name__)

router = APIRouter(tags=["websocket"])


async def _authenticate_ws(token: str | None) -> int | None:
    """Validate JWT token and return user_id, or None if invalid."""
    if not token:
        return None
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        user_id = payload.get("sub")
        token_type = payload.get("type")
        if user_id and token_type == "access":
            return int(user_id)
    except (JWTError, ValueError, TypeError):
        pass
    return None


@router.websocket("/ws/progress/{user_id}")
async def progress_websocket(
    websocket: WebSocket,
    user_id: int,
    token: str | None = Query(default=None),
):
    """
    WebSocket endpoint for real-time AI progress updates.
    Requires JWT token as query parameter: /ws/progress/{user_id}?token=<jwt>

    Events emitted:
    - roadmap_generating: {progress: 0-100, message: "..."}
    - test_generating: {progress: 0-100, message: "..."}
    - test_grading: {progress: 0-100, message: "..."}
    - roadmap_complete: {progress: 100, data: {...}}
    - test_complete: {progress: 100, data: {...}}
    - error: {progress: -1, message: "..."}
    """
    authenticated_user_id = await _authenticate_ws(token)
    if authenticated_user_id is None or authenticated_user_id != user_id:
        await websocket.accept()
        await websocket.send_json({"detail": "Unauthorized"})
        await websocket.close(code=4003)
        return

    await progress_manager.connect(user_id, websocket)
    try:
        # Keep connection alive; client can send heartbeats
        while True:
            data = await websocket.receive_text()
            # Handle ping/pong for keepalive
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        progress_manager.disconnect(user_id, websocket)
        logger.info("WebSocket client disconnected: user %d", user_id)
    except Exception as e:
        progress_manager.disconnect(user_id, websocket)
        logger.error("WebSocket error for user %d: %s", user_id, e)
