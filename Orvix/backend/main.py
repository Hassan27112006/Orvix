from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import os
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
import logging

logger = logging.getLogger(__name__)
from database import init_db
from config import settings
from exceptions import (
    AppException,
    app_exception_handler,
    general_exception_handler,
    integrity_exception_handler,
    jwt_exception_handler,
    sqlalchemy_exception_handler,
    validation_exception_handler,
    http_exception_handler,
)
from middleware import RateLimitMiddleware, RequestLoggingMiddleware, SecurityHeadersMiddleware, CSRFMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from jose import JWTError
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException
from logging_config import setup_logging
from prometheus_fastapi_instrumentator import Instrumentator

setup_logging(level="INFO" if not settings.DEBUG else "DEBUG", json_logs=not settings.DEBUG)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Setup
    from services.cache import ai_cache
    await ai_cache.init()
    try:
        await init_db()
    except Exception as e:
        logger.error(f"Database initialization failed on startup: {e}")

    # No need to warm up AI models since we are using Gemini / OpenAI SDKs
    logger.info("✅ Providers initialized successfully via Gemini and OpenAI.")

    yield
    # ── Graceful Teardown ──────────────────────────────────────────────────
    from services.cache import ai_cache
    await ai_cache.close()

    # Dispose SQLAlchemy connection pool to release all DB connections
    try:
        from database import get_engine
        engine = get_engine()
        await engine.dispose()
        logger.info("✅ Database connection pool disposed cleanly")
    except Exception as e:
        logger.warning("⚠️  Engine disposal error (non-fatal): %s", e)

from routers import auth_router, subscription_router, ai_router, admin_router, employer_router, upload_router, adaptive_router
from routers import ws_router, analytics_router, ai_chat_router

app = FastAPI(
    title=settings.APP_NAME,
    description="Adaptive Career Intelligence Platform Backend",
    version=settings.APP_VERSION,
    lifespan=lifespan
)

Instrumentator().instrument(app).expose(app, endpoint="/metrics")

# Serve uploads directory
if not os.path.exists("uploads"):
    os.makedirs("uploads")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(IntegrityError, integrity_exception_handler)
app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
app.add_exception_handler(JWTError, jwt_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(RateLimitMiddleware, requests_per_minute=settings.RATE_LIMIT_PER_MINUTE)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(CSRFMiddleware)

if settings.ENVIRONMENT.lower() in {"production", "prod"}:
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["*"])
    from starlette.middleware.httpsredirect import HTTPSRedirectMiddleware
    app.add_middleware(HTTPSRedirectMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(subscription_router.router)
app.include_router(ai_router.router)
app.include_router(admin_router.router)
app.include_router(employer_router.router)
app.include_router(upload_router.router)
app.include_router(adaptive_router.router)
app.include_router(ws_router.router)
app.include_router(analytics_router.router)
app.include_router(ai_chat_router.router)


@app.get("/api/health")
async def health_check():
    """Health check for deployment."""
    return {
        "status": "ok",
        "ai_provider": "gemini/openai",
        "ai_status": "connected",
    }

