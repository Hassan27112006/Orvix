from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, timezone
from uuid import UUID, uuid4
from sqlalchemy import Column, DateTime

def utcnow():
    return datetime.now(timezone.utc)

class UserBase(SQLModel):
    email: str = Field(unique=True, index=True)
    full_name: Optional[str] = None
    role: str = Field(default="USER") # USER, ADMIN, RECRUITER
    is_active: bool = Field(default=True)
    mentor_message_count: int = Field(default=0)

class User(UserBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str
    
    # Relationships
    subscriptions: List["Subscription"] = Relationship(back_populates="user")
    manual_payments: List["ManualPayment"] = Relationship(back_populates="user")
    roadmaps: List["Roadmap"] = Relationship(back_populates="user")

class Plan(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True) # Free, Pro, Premium
    price: float = Field(default=0.0)
    billing_cycle: str = Field(default="monthly")
    
    subscriptions: List["Subscription"] = Relationship(back_populates="plan")

class Subscription(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    plan_id: int = Field(foreign_key="plan.id")
    status: str = Field(default="active")
    start_date: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))
    end_date: Optional[datetime] = Field(default=None, sa_column=Column(DateTime(timezone=True), nullable=True))
    
    user: User = Relationship(back_populates="subscriptions")
    plan: Plan = Relationship(back_populates="subscriptions")

class ManualPayment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    plan_id: Optional[int] = Field(default=None, foreign_key="plan.id")
    method: str = Field(...)
    transaction_id: str = Field(unique=True)
    screenshot_url: str
    status: str = Field(default="pending")
    created_at: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))
    
    user: User = Relationship(back_populates="manual_payments")
    plan: Optional[Plan] = Relationship()

class Roadmap(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    title: str
    description: Optional[str] = None
    created_at: datetime = Field(default_factory=utcnow, sa_column=Column(DateTime(timezone=True)))
    
    user: User = Relationship(back_populates="roadmaps")


class RefreshToken(SQLModel, table=True):
    """
    Stores refresh token hashes for rotation + revocation.
    The raw refresh token is never stored.
    """
    id: UUID = Field(default_factory=uuid4, primary_key=True, index=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    token_hash: str = Field(index=True, unique=True)
    revoked_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )
    created_at: datetime = Field(
        default_factory=utcnow,
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
    expires_at: datetime = Field(
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )

    user: User = Relationship()
