from datetime import timedelta, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from database import get_session
from models import User, RefreshToken
from auth import (
    verify_password,
    get_password_hash,
    create_access_token,
    generate_csrf_token,
    generate_refresh_token_value,
    hash_refresh_token,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    get_current_active_user,
)
from config import settings
from pydantic import BaseModel, Field, field_validator
import re

router = APIRouter(prefix="/api/auth", tags=["auth"])

class UserCreate(BaseModel):
    email: str
    password: str = Field(min_length=8)
    full_name: str | None = None

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str):
        if not re.search(r"[A-Za-z]", v) or not re.search(r"[0-9]", v):
            raise ValueError("Password must contain both letters and numbers")
        return v

class Token(BaseModel):
    access_token: str
    token_type: str

def _set_auth_cookies(response: Response, access_token: str, refresh_token: str, csrf_token: str):
    secure = settings.ENVIRONMENT == "production"
    cookie_common = {
        "httponly": True,
        "secure": secure,
        "samesite": "lax",
        "path": "/",
    }
    if access_token:
        response.set_cookie(
            key="access_token",
            value=access_token,
            max_age=int(timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES).total_seconds()),
            **cookie_common,
        )
    if refresh_token:
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            max_age=int(timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS).total_seconds()),
            **cookie_common,
        )
    # Double-submit CSRF cookie: readable by JS, must match X-CSRF-Token header.
    response.set_cookie(
        key="csrf_token",
        value=csrf_token,
        max_age=int(timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS).total_seconds()),
        httponly=False,
        secure=secure,
        samesite="lax",
        path="/",
    )


async def _issue_refresh_token(session: AsyncSession, user_id: int) -> str:
    raw = generate_refresh_token_value()
    token_hash = hash_refresh_token(raw)
    expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    session.add(RefreshToken(user_id=user_id, token_hash=token_hash, expires_at=expires_at))
    await session.commit()
    return raw


async def _revoke_refresh_token(session: AsyncSession, token_hash: str):
    stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash, RefreshToken.revoked_at.is_(None))
    rt = (await session.execute(stmt)).scalars().first()
    if rt:
        rt.revoked_at = datetime.now(timezone.utc)
        session.add(rt)
        await session.commit()

@router.post("/register", response_model=Token)
async def register(request: Request, response: Response, user: UserCreate, session: AsyncSession = Depends(get_session)):
    from services.rate_limit import auth_rate_limiter
    client_ip = request.client.host if request.client else "unknown"
    await auth_rate_limiter.check_limit(client_ip)

    statement = select(User).where(User.email == user.email)
    existing_user = (await session.execute(statement)).scalars().first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
        
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email, 
        hashed_password=hashed_password, 
        full_name=user.full_name
    )
    
    try:
        session.add(db_user)
        await session.commit()
        await session.refresh(db_user)
    except Exception as e:
        await session.rollback()
        raise HTTPException(status_code=500, detail="Database insertion failed")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(db_user.id)}, expires_delta=access_token_expires
    )
    refresh_token = await _issue_refresh_token(session, db_user.id)
    csrf = generate_csrf_token()
    _set_auth_cookies(response, access_token, refresh_token, csrf)
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/login", response_model=Token)
async def login(
    request: Request,
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_session),
):
    from services.rate_limit import auth_rate_limiter
    client_ip = request.client.host if request.client else "unknown"
    await auth_rate_limiter.check_limit(client_ip)

    statement = select(User).where(User.email == form_data.username)
    user = (await session.execute(statement)).scalars().first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    refresh_token = await _issue_refresh_token(session, user.id)
    csrf = generate_csrf_token()
    _set_auth_cookies(response, access_token, refresh_token, csrf)
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/refresh", response_model=Token)
async def refresh_token(request: Request, response: Response, session: AsyncSession = Depends(get_session)):
    token = request.cookies.get("refresh_token")
    if not token:
        raise HTTPException(status_code=401, detail="Missing refresh token")
    token_hash = hash_refresh_token(token)

    stmt = select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    rt = (await session.execute(stmt)).scalars().first()
    if not rt or rt.revoked_at is not None or rt.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    # Rotate: revoke old and issue new
    await _revoke_refresh_token(session, token_hash)
    new_refresh = await _issue_refresh_token(session, rt.user_id)

    access = create_access_token(data={"sub": str(rt.user_id)})
    csrf = generate_csrf_token()
    _set_auth_cookies(response, access, new_refresh, csrf)
    return {"access_token": access, "token_type": "bearer"}


@router.post("/logout")
async def logout(request: Request, response: Response, session: AsyncSession = Depends(get_session)):
    token = request.cookies.get("refresh_token")
    if token:
        await _revoke_refresh_token(session, hash_refresh_token(token))
    response.delete_cookie("access_token", path="/")
    response.delete_cookie("refresh_token", path="/")
    response.delete_cookie("csrf_token", path="/")
    return {"message": "Logged out"}


@router.get("/csrf")
async def csrf(response: Response):
    csrf = generate_csrf_token()
    # set cookie only; frontend reads it and sends it back as header
    _set_auth_cookies(response, access_token="", refresh_token="", csrf_token=csrf)
    return {"csrf_token": csrf}


@router.get("/me")
async def me(current_user: User = Depends(get_current_active_user)):
    return {"id": current_user.id, "email": current_user.email, "full_name": current_user.full_name, "role": current_user.role}
