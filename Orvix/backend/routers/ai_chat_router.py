import json
import logging
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from auth import get_current_user
from models import User, Subscription, Plan, Roadmap
from services.ai.chat_service import process_chat_message
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select
from database import get_session

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/ai/chat", tags=["AI Mentor Chat"])

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

@router.post("", response_model=ChatResponse)
async def ai_mentor_chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session)
):
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
        
    # Verify if user has an active Pro or Premium plan
    stmt = select(Subscription).join(Plan).where(
        Subscription.user_id == current_user.id,
        Subscription.status == "active",
        Plan.name.in_(["Pro", "Premium"])
    )
    has_premium = (await session.execute(stmt)).first() is not None

    if not has_premium:
        if getattr(current_user, "mentor_message_count", 0) >= 5:
            raise HTTPException(
                status_code=403, 
                detail="Free trial limit reached (5/5). Please upgrade your plan to ask more questions!"
            )
        # Increment counter for free user
        current_user.mentor_message_count = getattr(current_user, "mentor_message_count", 0) + 1
        session.add(current_user)
        await session.commit()

    # Fetch user's latest roadmap to provide context to the AI mentor
    roadmap_context: str | None = None
    try:
        roadmap_stmt = (
            select(Roadmap)
            .where(Roadmap.user_id == current_user.id)
            .order_by(Roadmap.id.desc())
        )
        roadmap_result = await session.execute(roadmap_stmt)
        roadmap = roadmap_result.scalars().first()
        if roadmap:
            phases = json.loads(roadmap.description) if roadmap.description else []
            phase_names = ", ".join(p.get("name", "") for p in phases if p.get("name"))
            roadmap_context = f"Title: {roadmap.title}. Phases: {phase_names}."
    except Exception as e:
        logger.warning("Could not fetch roadmap context for user %s: %s", current_user.id, e)

    try:
        reply = await process_chat_message(
            current_user.id,
            request.message.strip(),
            is_premium=has_premium,
            roadmap_context=roadmap_context
        )
        return ChatResponse(reply=reply)
    except Exception as e:
        logger.error("Chat generation error: %s", str(e))
        return ChatResponse(reply="AI is currently busy, please try again later.")
