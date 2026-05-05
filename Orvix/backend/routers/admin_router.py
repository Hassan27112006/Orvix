from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from database import get_session
from models import User, ManualPayment, Plan, Subscription
from dependencies import require_role
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/admin", tags=["admin"])

@router.get("/payments/pending")
async def list_pending_payments(
    admin: User = Depends(require_role(["ADMIN"])),
    session: AsyncSession = Depends(get_session)
):
    """Admin endpoint to see all pending manual payments"""
    statement = select(ManualPayment).where(ManualPayment.status == "pending")
    payments = (await session.execute(statement)).scalars().all()
    # We also might want to join User but for now just return the dictionary
    results = []
    for p in payments:
        # Fetch user and plan separately (no Relationship on ManualPayment model)
        user = await session.get(User, p.user_id)
        plan = await session.get(Plan, p.plan_id) if p.plan_id else None
        results.append({
            "id": p.id,
            "user_email": user.email if user else "Unknown",
            "method": p.method,
            "transaction_id": p.transaction_id,
            "screenshot_url": p.screenshot_url,
            "plan_name": plan.name if plan else "Unknown",
            "created_at": p.created_at
        })
    return results

@router.post("/payments/{payment_id}/verify")
async def verify_manual_payment(
    payment_id: int,
    approve: bool,
    admin: User = Depends(require_role(["ADMIN"])),
    session: AsyncSession = Depends(get_session)
):
    """Admin endpoint to approve/reject manual payments"""
    payment = await session.get(ManualPayment, payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    if payment.status != "pending":
        raise HTTPException(status_code=400, detail=f"Payment already {payment.status}")
        
    payment.status = "approved" if approve else "rejected"
    session.add(payment)
    
    if approve:
        plan = None
        if payment.plan_id:
            plan = await session.get(Plan, payment.plan_id)
        if not plan:
            # Fallback
            stmt = select(Plan).where(Plan.name == "Pro")
            plan = (await session.execute(stmt)).scalars().first()

        if plan:
            end_date = None
            if plan.billing_cycle == "monthly":
                end_date = datetime.now(timezone.utc) + timedelta(days=30)
            
            sub = Subscription(
                user_id=payment.user_id, 
                plan_id=plan.id, 
                status="active",
                end_date=end_date
            )
            session.add(sub)
            logger.info(f"Activated subscription for user {payment.user_id} with plan {plan.name}")
    
    await session.commit()
    return {"message": "Payment verification completed", "status": payment.status}

@router.get("/analytics")
async def get_analytics(
    admin: User = Depends(require_role(["ADMIN"])),
    session: AsyncSession = Depends(get_session)
):
    stmt_manual = select(ManualPayment).where(ManualPayment.status == "approved")
    approved_manual = len((await session.execute(stmt_manual)).scalars().all())
    
    return {
        "total_manual_approved": approved_manual,
        "message": "Analytics fetched successfully"
    }

@router.get("/users")
async def list_users(
    admin: User = Depends(require_role(["ADMIN"])),
    session: AsyncSession = Depends(get_session)
):
    statement = select(User)
    users = (await session.execute(statement)).scalars().all()
    return [{"id": u.id, "email": u.email, "role": u.role} for u in users]
