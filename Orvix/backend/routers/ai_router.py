import json
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from database import get_session
from auth import get_current_active_user
from dependencies import require_premium_plan
from models import User, Roadmap, Subscription, Plan
from pydantic import BaseModel

from services.ai import get_ai_provider

router = APIRouter(prefix="/api/ai", tags=["ai"])

class RoadmapRequest(BaseModel):
    career_goal: str
    current_experience_level: str # Beginner, Intermediate, Advanced
    
@router.post("/generate-roadmap")
async def generate_roadmap(
    req: RoadmapRequest,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session)
):
    """
    Generates a career learning roadmap via Ollama/Mistral.
    Open to all logged-in users, but free users have limits.
    """
    system_prompt = (
        "You are an expert career mentor. Create a structured JSON roadmap "
        "for the goal provided. Structure: {\"title\": \"...\", \"phases\": [{\"name\": \"...\", \"topics\": [\"...\"]}]}"
    )
    
    try:
        # Check if premium (for roadmap generation model selection)
        stmt = select(Subscription).join(Plan).where(
            Subscription.user_id == current_user.id,
            Subscription.status == "active",
            Plan.name.in_(["Pro", "Premium"])
        )
        has_premium = (await session.execute(stmt)).first() is not None
        provider = get_ai_provider(has_premium)
        
        roadmap_data = await provider.generate_json(
            prompt=f"Goal: {req.career_goal}, Level: {req.current_experience_level}",
            system_prompt=system_prompt,
        )

        # If AI returned an error wrapper, use fallback
        if "error" in roadmap_data and "phases" not in roadmap_data:
            roadmap_data = {
                "title": f"Basic Roadmap for {req.career_goal}",
                "phases": [
                    {
                        "name": "Phase 1: Getting Started",
                        "topics": ["Basics", "Fundamentals", "Setup"]
                    },
                    {
                        "name": "Phase 2: Core Concepts",
                        "topics": ["Primary Tools", "Best Practices", "Common Patterns"]
                    }
                ]
            }
    except (ConnectionError, TimeoutError):
        # Fallback for when Ollama is not running
        roadmap_data = {
            "title": f"Basic Roadmap for {req.career_goal}",
            "phases": [
                {
                    "name": "Phase 1: Getting Started",
                    "topics": ["Basics", "Fundamentals", "Setup"]
                },
                {
                    "name": "Phase 2: Core Concepts",
                    "topics": ["Primary Tools", "Best Practices", "Common Patterns"]
                }
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")

    # Save roadmap to DB
    db_roadmap = Roadmap(
        user_id=current_user.id,
        title=roadmap_data.get('title', f"Roadmap for {req.career_goal}"),
        description=json.dumps(roadmap_data.get('phases', []))
    )
    session.add(db_roadmap)
    await session.commit()
    await session.refresh(db_roadmap)
    
    return {"roadmap_id": db_roadmap.id, "data": roadmap_data}


@router.get("/roadmap")
async def get_user_roadmap(
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session)
):
    """Returns the latest roadmap for the current user."""
    stmt = (
        select(Roadmap)
        .where(Roadmap.user_id == current_user.id)
        .order_by(Roadmap.id.desc())
    )
    result = await session.execute(stmt)
    roadmap = result.scalars().first()
    if not roadmap:
        return {"roadmap": None}

    try:
        phases = json.loads(roadmap.description) if roadmap.description else []
    except Exception:
        phases = []

    return {
        "roadmap": {
            "id": roadmap.id,
            "title": roadmap.title,
            "phases": phases,
            "phase_count": len(phases),
        }
    }
