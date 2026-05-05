from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Optional
import logging

logger = logging.getLogger(__name__)

# Lazy import to avoid circular imports
_settings = None

def get_settings():
    """Lazy load settings to avoid circular import"""
    global _settings
    if _settings is None:
        from config import settings as s
        _settings = s
    return _settings


_engine_instance = None

def get_engine():
    """Create and return async engine lazily"""
    global _engine_instance
    if _engine_instance is None:
        try:
            settings = get_settings()
            _engine_instance = create_async_engine(
                settings.DATABASE_URL,
                echo=settings.DEBUG,
                future=True,
                pool_pre_ping=True,
                pool_size=20,
                max_overflow=10,
            )
        except Exception as e:
            logger.critical(f"Database engine initialization failed. Fallback triggered: {e}")
            raise
    return _engine_instance


async def init_db():
    """Initialize database - create tables in dev, rely on migrations in prod"""
    settings = get_settings()
    
    if settings.ENVIRONMENT.lower() in {"production", "prod"}:
        logger.info("Production mode: skipping auto table creation (using migrations)")
        return

    logger.info("Development mode: creating tables automatically")
    import models
    import models_adaptive  # noqa: F401 – register new adaptive tables with SQLModel metadata
    engine = get_engine()
    try:
        async with engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)
    except Exception as e:
        logger.error(f"Failed to auto-create tables: {e}")

    # Seed baseline plans (idempotent)
    await _seed_plans()


async def _seed_plans():
    """Seed default plans if they don't exist"""
    from sqlmodel import select
    from models import Plan
    
    async_session = sessionmaker(get_engine(), class_=AsyncSession, expire_on_commit=False)
    async with async_session() as session:
        try:
            existing = (await session.execute(select(Plan))).scalars().first()
            if not existing:
                session.add_all(
                    [
                        Plan(name="Free", price=0.0, billing_cycle="monthly"),
                        Plan(name="Pro", price=15.0, billing_cycle="monthly"),
                        Plan(name="Premium", price=35.0, billing_cycle="monthly"),
                    ]
                )
                await session.commit()
                logger.info("Seeded default plans: Free, Pro, Premium")
            await session.rollback()
        except Exception as rollback_err:
            pass


@asynccontextmanager
async def get_session_context() -> AsyncGenerator[AsyncSession, None]:
    """Context manager for database sessions"""
    async_session = sessionmaker(
        get_engine(), class_=AsyncSession, expire_on_commit=False
    )
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for FastAPI endpoints"""
    async with get_session_context() as session:
        yield session
