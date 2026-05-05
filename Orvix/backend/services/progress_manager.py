"""
WebSocket progress manager for real-time AI operation updates.
Uses in-memory pub/sub to broadcast progress to connected clients.
"""
import asyncio
import logging
from collections import defaultdict
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ProgressManager:
    """
    Manages WebSocket connections and broadcasts progress events to users.

    Usage in AI service:
        await progress_manager.send_progress(user_id, "roadmap_generating", 30, "Analyzing career goal...")
    """

    def __init__(self):
        # user_id -> set of connected WebSocket clients
        self._connections: dict[int, set[WebSocket]] = defaultdict(set)

    async def connect(self, user_id: int, websocket: WebSocket) -> None:
        """Register a new WebSocket connection for a user."""
        await websocket.accept()
        self._connections[user_id].add(websocket)
        logger.info("WebSocket connected for user %d (total: %d)", user_id, len(self._connections[user_id]))

    def disconnect(self, user_id: int, websocket: WebSocket) -> None:
        """Remove a WebSocket connection."""
        self._connections[user_id].discard(websocket)
        if not self._connections[user_id]:
            del self._connections[user_id]
        logger.info("WebSocket disconnected for user %d", user_id)

    async def send_progress(
        self,
        user_id: int,
        event: str,
        progress: int,
        message: str,
        data: dict | None = None,
    ) -> None:
        """
        Broadcast progress event to all connected clients for a user.

        Args:
            user_id: Target user
            event: Event type (e.g. "roadmap_generating", "test_grading")
            progress: Percentage 0-100
            message: Human-readable status message
            data: Optional extra data
        """
        if user_id not in self._connections:
            return  # No connected clients

        payload = {
            "event": event,
            "progress": progress,
            "message": message,
        }
        if data:
            payload["data"] = data

        dead_sockets = set()
        for ws in self._connections[user_id]:
            try:
                await ws.send_json(payload)
            except Exception:
                dead_sockets.add(ws)

        # Clean up dead connections
        for ws in dead_sockets:
            self._connections[user_id].discard(ws)

    async def send_complete(self, user_id: int, event: str, result: dict | None = None) -> None:
        """Send completion event."""
        await self.send_progress(user_id, event, 100, "Complete", data=result)

    async def send_error(self, user_id: int, event: str, error_msg: str) -> None:
        """Send error event."""
        await self.send_progress(user_id, f"{event}_error", -1, error_msg)


# Global singleton
progress_manager = ProgressManager()
