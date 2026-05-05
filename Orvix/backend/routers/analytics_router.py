"""
Analytics router — user progress and admin platform analytics.
"""
import logging
from fastapi import APIRouter, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
from pydantic import BaseModel

from auth import get_current_active_user
from database import get_session
from dependencies import require_role
from models import User
from services.analytics import analytics_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


# ──────────────────────────────────────────────
# User endpoints
# ──────────────────────────────────────────────

@router.get("/user/progress")
async def user_progress(
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Get current user's overall learning progress."""
    return await analytics_service.get_user_progress(session, current_user.id)


class EventPayload(BaseModel):
    event_type: str
    data: dict | None = None

@router.post("/track")
async def track_event_api(
    payload: EventPayload,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session),
):
    """Track generic user interactions"""
    await analytics_service.track_event(
        session, current_user.id, payload.event_type, payload.data
    )
    return {"success": True}

# ──────────────────────────────────────────────
# Admin endpoints
# ──────────────────────────────────────────────

@router.get("/admin/dropout-points")
async def admin_dropout_points(
    days: int = 7,
    admin: User = Depends(require_role(["ADMIN"])),
    session: AsyncSession = Depends(get_session),
):
    """Admin: phases where users stop progressing (inactive for N+ days)."""
    return await analytics_service.get_dropout_points(session, days_inactive=days)


@router.get("/admin/hardest-topics")
async def admin_hardest_topics(
    limit: int = 20,
    admin: User = Depends(require_role(["ADMIN"])),
    session: AsyncSession = Depends(get_session),
):
    """Admin: topics with the lowest average scores across all users."""
    return await analytics_service.get_hardest_topics(session, limit=limit)


@router.get("/admin/overview")
async def admin_overview(
    admin: User = Depends(require_role(["ADMIN"])),
    session: AsyncSession = Depends(get_session),
):
    """Admin: platform-wide statistics overview."""
    return await analytics_service.get_platform_overview(session)
