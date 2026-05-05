from fastapi import Depends, HTTPException, status
from auth import get_current_active_user
from models import User, Subscription
from sqlmodel.ext.asyncio.session import AsyncSession
from database import get_session
from datetime import datetime, timezone
from sqlalchemy.orm import selectinload
from sqlmodel import select


def require_role(allowed_roles: list[str]):
    """Dependency to require specific user roles"""
    def role_checker(current_user: User = Depends(get_current_active_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operation not permitted"
            )
        return current_user
    return role_checker


async def require_premium_plan(
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session)
):
    """
    Dependency to require Pro or Premium subscription.
    Uses efficient single query instead of multiple refresh calls.
    """
    # Admins always have access
    if current_user.role == "ADMIN":
        return current_user
    
    # Efficiently query active subscriptions with plan info in one query
    now = datetime.now(timezone.utc)
    stmt = (
        select(Subscription, User)  # Join for efficiency
        .join(User, Subscription.user_id == User.id)
        .options(selectinload(Subscription.plan))
        .where(
            Subscription.user_id == current_user.id,
            Subscription.status == "active",
            (Subscription.end_date.is_(None)) | (Subscription.end_date > now)
        )
    )
    results = (await session.execute(stmt)).scalars()
    
    has_premium = False
    for sub, _ in results:
        if sub.plan and sub.plan.name in ["Pro", "Premium"]:
            has_premium = True
            break
    
    if not has_premium:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Premium subscription required for this feature"
        )
    
    return current_user


async def get_user_subscription(
    current_user: User = Depends(get_current_active_user),
    session: AsyncSession = Depends(get_session)
):
    """
    Get current user's active subscription with plan details.
    Returns None if user has no active subscription.
    """
    if current_user.role == "ADMIN":
        return {"plan": {"name": "Admin", "price": 0}, "status": "active"}
    
    now = datetime.now(timezone.utc)
    stmt = (
        select(Subscription)
        .options(selectinload(Subscription.plan))
        .where(
            Subscription.user_id == current_user.id,
            Subscription.status == "active",
            (Subscription.end_date.is_(None)) | (Subscription.end_date > now)
        )
        .order_by(Subscription.start_date.desc())
        .limit(1)
    )
    result = (await session.execute(stmt)).scalars()
    subscription = result.first()
    
    if not subscription:
        return {"plan": {"name": "Free", "price": 0}, "status": "none"}
    
    return {
        "plan": {"name": subscription.plan.name, "price": subscription.plan.price} if subscription.plan else {"name": "Unknown", "price": 0},
        "status": subscription.status,
        "end_date": subscription.end_date.isoformat() if subscription.end_date else None
    }
