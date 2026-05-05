from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from database import get_session
from models import User
from dependencies import require_role

router = APIRouter(prefix="/api/employers", tags=["employers"])

@router.get("/search")
async def search_candidates(
    skills: str = "",
    recruiter: User = Depends(require_role(["RECRUITER", "ADMIN"])),
    session: AsyncSession = Depends(get_session)
):
    """
    Dummy endpoint for recruiters to search candidates by skill.
    """
    return {"candidates": []}

@router.get("/profile/{user_id}")
async def view_public_profile(
    user_id: int,
    session: AsyncSession = Depends(get_session)
):
    """
    Public profile endpoint. Hide sensitive data.
    """
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    return {
        "id": user.id,
        "full_name": user.full_name,
        "verified_badges": [],  # Requires badge implementation
        "readiness_score": 85   # Mock score
    }
