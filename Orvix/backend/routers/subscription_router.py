from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
import logging

from database import get_session
from models import User, ManualPayment, Subscription, Plan
from auth import get_current_active_user
from dependencies import require_role, get_user_subscription
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/subscriptions", tags=["subscriptions"])


@router.get("/plans")
async def list_plans(session: AsyncSession = Depends(get_session)):
    """List all available subscription plans"""
    plans = (await session.execute(select(Plan))).scalars().all()
    return [{"id": p.id, "name": p.name, "price": p.price, "billing_cycle": p.billing_cycle} for p in plans]


class ManualPaymentRequest(BaseModel):
    method: str
    transaction_id: str
    screenshot_url: str
    plan_id: int


@router.post("/manual/submit")
async def submit_manual_payment(
    payment: ManualPaymentRequest,
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session)
):
    """Submit a manual payment (JazzCash/Easypaisa) for admin review"""
    # Check if transaction_id exists to prevent duplicates
    stmt = select(ManualPayment).where(ManualPayment.transaction_id == payment.transaction_id)
    if (await session.execute(stmt)).scalars().first():
        raise HTTPException(status_code=400, detail="Transaction ID already exists")

    # Validate method
    valid_methods = ["JazzCash", "Easypaisa", "Bank Transfer"]
    if payment.method not in valid_methods:
        raise HTTPException(status_code=400, detail=f"Invalid payment method. Must be one of: {valid_methods}")

    new_payment = ManualPayment(
        user_id=current_user.id,
        plan_id=payment.plan_id,
        method=payment.method,
        transaction_id=payment.transaction_id,
        screenshot_url=payment.screenshot_url,
        status="pending"
    )
    session.add(new_payment)
    await session.commit()
    
    return {"message": "Payment submitted for admin review", "status": "pending", "payment_id": new_payment.id}


@router.get("/current")
async def get_current_subscription(
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session)
):
    """Get current user's active subscription"""
    return await get_user_subscription(current_user, session)
